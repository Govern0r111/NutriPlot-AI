"""
GeoJSON Optimization Utilities
Optimize GeoJSON serialization and coordinate precision
"""
import logging
from typing import Any, Dict, List, Union
from shapely.geometry import shape, mapping
from shapely.geometry.base import BaseGeometry
import json

logger = logging.getLogger(__name__)


def simplify_geometry(geometry: BaseGeometry, tolerance: float = 0.0001) -> BaseGeometry:
    """
    Simplify geometry using Douglas-Peucker algorithm
    
    Args:
        geometry: Shapely geometry object
        tolerance: Simplification tolerance (smaller = more detail)
                   Default 0.0001 degrees ≈ 11 meters at equator
    
    Returns:
        Simplified geometry
    """
    try:
        simplified = geometry.simplify(tolerance, preserve_topology=True)
        
        # Log simplification results
        if hasattr(geometry, 'coords'):
            original_points = len(list(geometry.coords))
            simplified_points = len(list(simplified.coords))
            reduction = (1 - simplified_points / original_points) * 100
            logger.debug(f"Simplified geometry: {original_points} -> {simplified_points} points ({reduction:.1f}% reduction)")
        
        return simplified
    except Exception as e:
        logger.warning(f"Geometry simplification failed: {e}")
        return geometry


def round_coordinates(geojson: Dict[str, Any], precision: int = 6) -> Dict[str, Any]:
    """
    Round coordinates in GeoJSON to specified precision
    Reduces payload size significantly
    
    Args:
        geojson: GeoJSON dictionary
        precision: Number of decimal places (6 = ~10cm accuracy)
    
    Returns:
        GeoJSON with rounded coordinates
    """
    def round_coord(coord: List[float]) -> List[float]:
        """Round a single coordinate [lon, lat] or [lon, lat, elevation]"""
        return [round(c, precision) for c in coord]
    
    def round_coords(coords: Union[List, tuple]) -> List:
        """Recursively round all coordinates"""
        if isinstance(coords[0], (int, float)):
            # Single coordinate [lon, lat]
            return round_coord(coords)
        else:
            # Nested coordinates
            return [round_coords(c) for c in coords]
    
    if "coordinates" in geojson:
        geojson["coordinates"] = round_coords(geojson["coordinates"])
    
    if "geometries" in geojson:  # GeometryCollection
        for geom in geojson["geometries"]:
            round_coordinates(geom, precision)
    
    if "features" in geojson:  # FeatureCollection
        for feature in geojson["features"]:
            if "geometry" in feature and feature["geometry"]:
                round_coordinates(feature["geometry"], precision)
    
    return geojson


def optimize_geojson(
    geojson: Dict[str, Any],
    simplify: bool = True,
    simplify_tolerance: float = 0.0001,
    precision: int = 6
) -> Dict[str, Any]:
    """
    Optimize GeoJSON for faster serialization and smaller payload
    
    Args:
        geojson: GeoJSON dictionary
        simplify: Whether to simplify geometries
        simplify_tolerance: Simplification tolerance
        precision: Coordinate precision (decimal places)
    
    Returns:
        Optimized GeoJSON
    """
    # Simplify geometries if requested
    if simplify and "features" in geojson:
        for feature in geojson["features"]:
            if "geometry" in feature and feature["geometry"]:
                try:
                    geom = shape(feature["geometry"])
                    simplified = simplify_geometry(geom, simplify_tolerance)
                    feature["geometry"] = mapping(simplified)
                except Exception as e:
                    logger.warning(f"Failed to simplify feature geometry: {e}")
    
    # Round coordinates
    geojson = round_coordinates(geojson, precision)
    
    return geojson


def geojson_size_estimate(geojson: Dict[str, Any]) -> int:
    """
    Estimate serialized size of GeoJSON in bytes
    
    Args:
        geojson: GeoJSON dictionary
    
    Returns:
        Estimated size in bytes
    """
    return len(json.dumps(geojson).encode('utf-8'))


def create_feature_collection(features: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Create optimized GeoJSON FeatureCollection
    
    Args:
        features: List of feature dictionaries
    
    Returns:
        GeoJSON FeatureCollection
    """
    return {
        "type": "FeatureCollection",
        "features": features
    }


def lazy_serialize_features(features: List[Any], chunk_size: int = 100):
    """
    Lazy serialization of features for large datasets
    Yields features in chunks to reduce memory usage
    
    Args:
        features: List of feature objects
        chunk_size: Number of features per chunk
    
    Yields:
        Chunks of serialized features
    """
    for i in range(0, len(features), chunk_size):
        chunk = features[i:i + chunk_size]
        yield chunk


class GeoJSONOptimizer:
    """
    Helper class for GeoJSON optimization with configurable settings
    """
    
    def __init__(
        self,
        simplify: bool = True,
        simplify_tolerance: float = 0.0001,
        precision: int = 6,
        max_features_per_response: int = 1000
    ):
        self.simplify = simplify
        self.simplify_tolerance = simplify_tolerance
        self.precision = precision
        self.max_features_per_response = max_features_per_response
    
    def optimize(self, geojson: Dict[str, Any]) -> Dict[str, Any]:
        """Optimize GeoJSON with configured settings"""
        original_size = geojson_size_estimate(geojson)
        
        optimized = optimize_geojson(
            geojson,
            simplify=self.simplify,
            simplify_tolerance=self.simplify_tolerance,
            precision=self.precision
        )
        
        optimized_size = geojson_size_estimate(optimized)
        reduction = (1 - optimized_size / original_size) * 100
        
        logger.info(
            f"GeoJSON optimized: {original_size} -> {optimized_size} bytes "
            f"({reduction:.1f}% reduction)"
        )
        
        return optimized
    
    def paginate_features(
        self,
        features: List[Dict[str, Any]],
        page: int = 1,
        page_size: int = None
    ) -> Dict[str, Any]:
        """
        Paginate features to limit response size
        
        Args:
            features: List of features
            page: Page number (1-indexed)
            page_size: Number of features per page
        
        Returns:
            Paginated GeoJSON with metadata
        """
        page_size = page_size or self.max_features_per_response
        total_features = len(features)
        total_pages = (total_features + page_size - 1) // page_size
        
        start = (page - 1) * page_size
        end = start + page_size
        
        paginated_features = features[start:end]
        
        geojson = create_feature_collection(paginated_features)
        
        # Add pagination metadata
        geojson["metadata"] = {
            "page": page,
            "page_size": page_size,
            "total_features": total_features,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_prev": page > 1
        }
        
        return geojson
