"""
Geospatial Utility Functions
Helper functions for working with PostGIS geometries
"""
from geoalchemy2 import WKTElement
from shapely.geometry import Polygon, Point, shape
from shapely.validation import explain_validity
from typing import List, Tuple, Dict, Any
from sqlalchemy import text
from sqlalchemy.orm import Session


def validate_polygon(coordinates: List[List[float]]) -> Tuple[bool, str]:
    """
    Validate polygon coordinates
    
    Args:
        coordinates: List of [lng, lat] coordinate pairs
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check minimum points
    if len(coordinates) < 3:
        return False, "Polygon must have at least 3 points"
    
    # Check if polygon is closed (first point == last point)
    if coordinates[0] != coordinates[-1]:
        # Auto-close polygon
        coordinates.append(coordinates[0])
    
    # Check coordinate ranges
    for lng, lat in coordinates:
        if not -180 <= lng <= 180:
            return False, f"Longitude {lng} out of range (-180 to 180)"
        if not -90 <= lat <= 90:
            return False, f"Latitude {lat} out of range (-90 to 90)"
    
    # Create Shapely polygon to validate geometry
    try:
        poly = Polygon(coordinates)
        
        # Check if polygon is valid
        if not poly.is_valid:
            reason = explain_validity(poly)
            return False, f"Invalid polygon geometry: {reason}"
        
        # Check for self-intersection
        if not poly.is_simple:
            return False, "Polygon contains self-intersections"
        
        # Check minimum area (optional - prevents tiny polygons)
        if poly.area < 1e-10:
            return False, "Polygon area too small"
        
        return True, "Valid polygon"
        
    except Exception as e:
        return False, f"Error validating polygon: {str(e)}"


def coordinates_to_wkt(coordinates: List[List[float]]) -> str:
    """
    Convert coordinate list to WKT (Well-Known Text) format
    
    Args:
        coordinates: List of [lng, lat] pairs
        
    Returns:
        WKT string representation
    """
    # Ensure polygon is closed
    if coordinates[0] != coordinates[-1]:
        coordinates.append(coordinates[0])
    
    # Format as WKT: POLYGON((lng lat, lng lat, ...))
    points = ', '.join([f"{lng} {lat}" for lng, lat in coordinates])
    return f"POLYGON(({points}))"


def coordinates_to_geometry(coordinates: List[List[float]], srid: int = 4326) -> WKTElement:
    """
    Convert coordinates to PostGIS geometry object
    
    Args:
        coordinates: List of [lng, lat] pairs
        srid: Spatial Reference System ID (default 4326 = WGS84)
        
    Returns:
        WKTElement for SQLAlchemy
    """
    wkt = coordinates_to_wkt(coordinates)
    return WKTElement(wkt, srid=srid)


def point_to_geometry(lat: float, lng: float, srid: int = 4326) -> WKTElement:
    """
    Convert lat/lng to PostGIS POINT geometry
    
    Args:
        lat: Latitude
        lng: Longitude
        srid: Spatial Reference System ID
        
    Returns:
        WKTElement for SQLAlchemy
    """
    wkt = f"POINT({lng} {lat})"
    return WKTElement(wkt, srid=srid)


def calculate_area_from_coordinates(coordinates: List[List[float]]) -> Dict[str, float]:
    """
    Calculate area from polygon coordinates
    
    Args:
        coordinates: List of [lng, lat] pairs
        
    Returns:
        Dictionary with area in different units:
        - square_meters: Area in m²
        - acres: Area in acres
        - hectares: Area in hectares
    """
    try:
        # Create Shapely polygon
        poly = Polygon(coordinates)
        
        # Area from Shapely is in degrees² (not accurate for real area)
        # For accurate area, we need to use PostGIS ST_Area with geography cast
        # This is a rough approximation
        
        # Approximate conversion (rough estimate)
        # 1 degree ≈ 111 km at equator
        # This is NOT accurate and should use PostGIS for real calculations
        area_deg_sq = poly.area
        
        # Better approach: Use PostGIS directly (see calculate_area_postgis)
        # For now, return placeholder
        return {
            'square_meters': 0,
            'acres': 0,
            'hectares': 0,
            'note': 'Use calculate_area_postgis for accurate area calculation'
        }
        
    except Exception as e:
        return {
            'error': str(e),
            'square_meters': 0,
            'acres': 0,
            'hectares': 0
        }


def calculate_area_postgis(db: Session, geometry_wkt: str) -> Dict[str, float]:
    """
    Calculate accurate area using PostGIS ST_Area with geography cast
    
    Args:
        db: Database session
        geometry_wkt: WKT representation of geometry
        
    Returns:
        Dictionary with accurate area measurements
    """
    try:
        # Use PostGIS ST_Area with geography cast for accurate area in m²
        query = text("""
            SELECT 
                ST_Area(ST_GeomFromText(:wkt, 4326)::geography) as area_m2,
                ST_Area(ST_GeomFromText(:wkt, 4326)::geography) * 0.000247105 as area_acres,
                ST_Area(ST_GeomFromText(:wkt, 4326)::geography) * 0.0001 as area_hectares
        """)
        
        result = db.execute(query, {'wkt': geometry_wkt}).fetchone()
        
        return {
            'square_meters': round(result[0], 2) if result[0] else 0,
            'acres': round(result[1], 4) if result[1] else 0,
            'hectares': round(result[2], 4) if result[2] else 0
        }
        
    except Exception as e:
        print(f"Error calculating area: {e}")
        return {
            'square_meters': 0,
            'acres': 0,
            'hectares': 0,
            'error': str(e)
        }


def point_in_polygon(db: Session, lat: float, lng: float, polygon_id: str) -> bool:
    """
    Check if a point is inside a polygon
    
    Args:
        db: Database session
        lat: Point latitude
        lng: Point longitude
        polygon_id: Field ID to check against
        
    Returns:
        True if point is inside polygon
    """
    try:
        from models import Field
        
        query = text("""
            SELECT ST_Contains(
                boundary,
                ST_SetSRID(ST_MakePoint(:lng, :lat), 4326)
            ) as contains
            FROM fields
            WHERE id = :field_id AND deleted_at IS NULL
        """)
        
        result = db.execute(
            query,
            {'lng': lng, 'lat': lat, 'field_id': polygon_id}
        ).fetchone()
        
        return result[0] if result else False
        
    except Exception as e:
        print(f"Error checking point in polygon: {e}")
        return False


def find_nearby_points(
    db: Session,
    lat: float,
    lng: float,
    radius_meters: float = 1000,
    table: str = 'scans'
) -> List[Any]:
    """
    Find points within radius of a location
    
    Args:
        db: Database session
        lat: Center latitude
        lng: Center longitude
        radius_meters: Search radius in meters
        table: Table name to search ('scans' or 'fields')
        
    Returns:
        List of matching records
    """
    try:
        query = text(f"""
            SELECT id, 
                   ST_Distance(
                       location::geography,
                       ST_SetSRID(ST_MakePoint(:lng, :lat), 4326)::geography
                   ) as distance_meters
            FROM {table}
            WHERE ST_DWithin(
                location::geography,
                ST_SetSRID(ST_MakePoint(:lng, :lat), 4326)::geography,
                :radius
            )
            AND deleted_at IS NULL
            ORDER BY distance_meters
        """)
        
        results = db.execute(
            query,
            {'lng': lng, 'lat': lat, 'radius': radius_meters}
        ).fetchall()
        
        return results
        
    except Exception as e:
        print(f"Error finding nearby points: {e}")
        return []


def nearby_fields(
    db: Session,
    lat: float,
    lng: float,
    radius_meters: float = 5000,
    user_id: str = None
) -> List[Dict[str, Any]]:
    """
    Find fields within radius of a location
    
    Args:
        db: Database session
        lat: Center latitude
        lng: Center longitude
        radius_meters: Search radius in meters (default 5km)
        user_id: Optional user ID to filter by owner
        
    Returns:
        List of fields with distance information
    """
    try:
        user_filter = "AND user_id = :user_id" if user_id else ""
        
        query = text(f"""
            SELECT 
                id,
                name,
                user_id,
                ST_AsGeoJSON(boundary) as boundary_geojson,
                ST_Distance(
                    ST_Centroid(boundary)::geography,
                    ST_SetSRID(ST_MakePoint(:lng, :lat), 4326)::geography
                ) as distance_meters
            FROM fields
            WHERE ST_DWithin(
                ST_Centroid(boundary)::geography,
                ST_SetSRID(ST_MakePoint(:lng, :lat), 4326)::geography,
                :radius
            )
            AND deleted_at IS NULL
            {user_filter}
            ORDER BY distance_meters
        """)
        
        params = {'lng': lng, 'lat': lat, 'radius': radius_meters}
        if user_id:
            params['user_id'] = user_id
            
        results = db.execute(query, params).fetchall()
        
        fields = []
        for row in results:
            fields.append({
                'id': str(row[0]),
                'name': row[1],
                'user_id': str(row[2]),
                'boundary': row[3],
                'distance_meters': round(row[4], 2)
            })
        
        return fields
        
    except Exception as e:
        print(f"Error finding nearby fields: {e}")
        return []


def field_intersects(
    db: Session,
    coordinates: List[List[float]],
    exclude_field_id: str = None
) -> List[Dict[str, Any]]:
    """
    Find fields that intersect with given polygon
    Used to check for overlapping field boundaries
    
    Args:
        db: Database session
        coordinates: Polygon coordinates [[lng, lat], ...]
        exclude_field_id: Optional field ID to exclude from results
        
    Returns:
        List of intersecting fields
    """
    try:
        wkt = coordinates_to_wkt(coordinates)
        exclude_filter = "AND id != :exclude_id" if exclude_field_id else ""
        
        query = text(f"""
            SELECT 
                id,
                name,
                user_id,
                ST_AsGeoJSON(boundary) as boundary_geojson,
                ST_Area(
                    ST_Intersection(
                        boundary,
                        ST_GeomFromText(:wkt, 4326)
                    )::geography
                ) as intersection_area
            FROM fields
            WHERE ST_Intersects(
                boundary,
                ST_GeomFromText(:wkt, 4326)
            )
            AND deleted_at IS NULL
            {exclude_filter}
            ORDER BY intersection_area DESC
        """)
        
        params = {'wkt': wkt}
        if exclude_field_id:
            params['exclude_id'] = exclude_field_id
            
        results = db.execute(query, params).fetchall()
        
        fields = []
        for row in results:
            fields.append({
                'id': str(row[0]),
                'name': row[1],
                'user_id': str(row[2]),
                'boundary': row[3],
                'intersection_area_m2': round(row[4], 2)
            })
        
        return fields
        
    except Exception as e:
        print(f"Error checking field intersections: {e}")
        return []


def find_field_at_location(
    db: Session,
    lat: float,
    lng: float,
    user_id: str = None
) -> Dict[str, Any]:
    """
    Find field that contains given point coordinates
    
    Args:
        db: Database session
        lat: Point latitude
        lng: Point longitude
        user_id: Optional user ID to filter by owner
        
    Returns:
        Field dictionary if found, None otherwise
    """
    try:
        user_filter = "AND user_id = :user_id" if user_id else ""
        
        query = text(f"""
            SELECT 
                id,
                name,
                user_id,
                ST_AsGeoJSON(boundary) as boundary_geojson,
                created_at,
                updated_at
            FROM fields
            WHERE ST_Contains(
                boundary,
                ST_SetSRID(ST_MakePoint(:lng, :lat), 4326)
            )
            AND deleted_at IS NULL
            {user_filter}
            LIMIT 1
        """)
        
        params = {'lng': lng, 'lat': lat}
        if user_id:
            params['user_id'] = user_id
            
        result = db.execute(query, params).fetchone()
        
        if result:
            return {
                'id': str(result[0]),
                'name': result[1],
                'user_id': str(result[2]),
                'boundary': result[3],
                'created_at': result[4].isoformat() if result[4] else None,
                'updated_at': result[5].isoformat() if result[5] else None
            }
        
        return None
        
    except Exception as e:
        print(f"Error finding field at location: {e}")
        return None
