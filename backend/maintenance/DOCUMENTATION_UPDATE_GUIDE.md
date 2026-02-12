# Documentation Update Guide - NutriPlot AI Backend

## Overview

This guide provides a systematic approach to keeping documentation up-to-date as the codebase evolves. Well-maintained documentation ensures smooth onboarding, reduces support requests, and improves developer productivity.

---

## Documentation Files Overview

### Core Documentation
- **README.md** - Project overview, setup, and quick start guide
- **ARCHITECTURE.md** - System architecture and design decisions
- **TROUBLESHOOTING.md** - Common issues and solutions
- **ENVIRONMENT_VARIABLES.md** - Configuration reference
- **API_EXAMPLES.md** - API usage examples with code

### Phase Guides
- **PHASE_1_GUIDE.md** through **PHASE_18_GUIDE.md** - Detailed implementation guides
- **PHASE_XX_SUMMARY.md** - Phase completion summaries

### Maintenance Documentation
- **maintenance/MAINTENANCE_PLAYBOOK.md** - Ongoing maintenance procedures
- **maintenance/README.md** - Maintenance scripts documentation

### API Documentation
- **Auto-generated Swagger UI** at `/docs`
- **ReDoc** at `/redoc`

---

## When to Update Documentation

### 1. When Adding New API Endpoints

**Files to update:**
- `main.py` - Add endpoint with docstrings
- `API_EXAMPLES.md` - Add usage examples
- `README.md` - Update API section if major feature

**Checklist:**
```markdown
- [ ] Endpoint has comprehensive docstring
- [ ] Request/response examples added to docstrings
- [ ] Error responses documented
- [ ] Added to API_EXAMPLES.md with curl and code examples
- [ ] Added to README.md if it's a major feature
- [ ] Swagger UI tested (/docs)
```

**Example endpoint documentation:**
```python
@router.get("/scans", response_model=ScanList)
async def list_scans(
    field_id: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List all scans for the authenticated user.
    
    **Query Parameters:**
    - `field_id` (optional): Filter by specific field
    - `skip`: Number of records to skip (pagination)
    - `limit`: Maximum records to return (max: 100)
    
    **Returns:**
    - List of scan objects with metadata
    
    **Example:**
    ```bash
    curl -H "Authorization: Bearer YOUR_TOKEN" \
         "http://localhost:8000/api/v1/scans?field_id=abc123&limit=10"
    ```
    
    **Errors:**
    - 401: Not authenticated
    - 403: Forbidden (not your field)
    - 404: Field not found
    """
    # Implementation...
```

### 2. When Adding New Environment Variables

**Files to update:**
- `.env.example` - Add new variable with example value
- `ENVIRONMENT_VARIABLES.md` - Add description and usage
- `config.py` - Add to Settings class with validation
- `README.md` - Update if it's critical for setup

**Template entry for ENVIRONMENT_VARIABLES.md:**
```markdown
#### NEW_VARIABLE_NAME
- **Type:** string/integer/boolean
- **Default:** `default_value`
- **Required:** Yes/No
- **Description:** What this variable controls
- **Example:** `NEW_VARIABLE_NAME=example_value`
- **Used by:** Which modules/features use this
- **Notes:** Any special considerations
```

### 3. When Changing Configuration

**Files to update:**
- `.env.example` - Update default values or add new vars
- `config.py` - Update Settings class
- `ENVIRONMENT_VARIABLES.md` - Update descriptions
- Phase guides - Update configuration sections

**Example:**
```python
# In config.py - always document new settings
class Settings(BaseSettings):
    # New setting added in Phase 18
    DB_POOL_SIZE: int = Field(
        default=20,
        description="Database connection pool size. Increase for high traffic."
    )
```

### 4. When Fixing Bugs

**Files to update:**
- `TROUBLESHOOTING.md` - Add to known issues if applicable
- Phase guides - Update if bug was in documented code
- `CHANGELOG.md` (if exists) - Add to fixed issues

**Template for TROUBLESHOOTING.md:**
```markdown
### Issue: [Brief description]

**Symptoms:**
- Error message or behavior

**Cause:**
- Root cause explanation

**Solution:**
```python
# Code fix or command
```

**Prevention:**
- How to avoid this issue
```

### 5. When Adding New Features

**Files to update:**
- `README.md` - Update features section
- New `PHASE_XX_GUIDE.md` if substantial
- `API_EXAMPLES.md` - Add usage examples
- `ARCHITECTURE.md` - Update if architecture changed

**Feature documentation template:**
```markdown
## New Feature: [Name]

### Overview
Brief description of what the feature does.

### Use Cases
- Use case 1
- Use case 2

### Implementation
Key technical details and architecture.

### Usage
```python
# Code examples
```

### Configuration
Any new environment variables or settings.

### Testing
How to test the feature.
```

### 6. When Refactoring Code

**Files to update:**
- `ARCHITECTURE.md` - Update if structure changed
- Phase guides - Update code examples
- Comments and docstrings in code

**Ensure:**
- Old code examples are updated
- Import paths are correct
- Function signatures match documentation

### 7. When Updating Dependencies

**Files to update:**
- `requirements.txt` - Updated by `pip freeze`
- `README.md` - Update version requirements if needed
- Phase 1 guide - Update if dependency installation changed

**Document breaking changes:**
```markdown
### Dependency Update: [Package Name]

**Old version:** 1.0.0
**New version:** 2.0.0

**Breaking changes:**
- Change 1
- Change 2

**Migration steps:**
1. Step 1
2. Step 2

**Testing:** Run `pytest` to verify compatibility
```

---

## Documentation Standards

### Code Comments
```python
# Good: Explains WHY, not WHAT
# Cache results for 5 minutes to reduce database load during rapid field updates
@cache_result(ttl=300)
def get_field_by_id(field_id: str, db: Session):
    return db.query(Field).filter(Field.id == field_id).first()

# Bad: Explains WHAT (obvious from code)
# Get field by ID
def get_field_by_id(field_id: str, db: Session):
    return db.query(Field).filter(Field.id == field_id).first()
```

### Docstrings
```python
# Good: Complete docstring
def calculate_fertilizer(deficiency: str, severity: str, area_hectares: float) -> dict:
    """
    Calculate fertilizer recommendation based on deficiency analysis.
    
    Uses standard NPK application rates adjusted for deficiency severity
    and field area to determine fertilizer quantity and cost.
    
    Args:
        deficiency: Type of nutrient deficiency (Nitrogen, Phosphorus, Potassium)
        severity: Severity level (mild, moderate, severe)
        area_hectares: Field area in hectares
    
    Returns:
        dict: {
            'fertilizer_type': str,
            'quantity_kg': float,
            'cost_usd': float,
            'application_rate': float
        }
    
    Raises:
        ValueError: If deficiency type is not recognized
    
    Example:
        >>> calculate_fertilizer('Nitrogen', 'severe', 10.5)
        {'fertilizer_type': 'Urea (46-0-0)', 'quantity_kg': 525.0, ...}
    """
    # Implementation...
```

### Markdown Files

**Structure:**
```markdown
# Title (H1 - Only one per file)

## Section (H2)

### Subsection (H3)

#### Detail (H4)

- Bullet points
- For lists

1. Numbered lists
2. For steps

**Bold** for emphasis
*Italic* for terms

`code` for inline code
```language
code blocks for multi-line
```

[Links](url) for references
```

**Tables:**
```markdown
| Column 1 | Column 2 | Column 3 |
|----------|----------|----------|
| Value 1  | Value 2  | Value 3  |
```

---

## Documentation Review Checklist

### Monthly Review (1st of month)

```markdown
## Documentation Review - [Month YYYY]

### README.md
- [ ] Project description accurate
- [ ] Setup instructions work
- [ ] Links are valid
- [ ] Version numbers current
- [ ] Features list updated

### API Documentation
- [ ] All endpoints documented
- [ ] Examples work
- [ ] Error responses complete
- [ ] Swagger UI accessible

### Configuration
- [ ] .env.example up-to-date
- [ ] ENVIRONMENT_VARIABLES.md complete
- [ ] No secrets in documentation

### Phase Guides
- [ ] Code examples work
- [ ] Dependencies correct
- [ ] Screenshots updated (if any)

### Maintenance Docs
- [ ] Scripts documented
- [ ] Playbook current
- [ ] Contact info updated

### Notes:
[Any updates made or issues found]
```

### After Each Phase/Feature

```markdown
## Phase [X] Documentation Review

### Created
- [ ] PHASE_X_GUIDE.md
- [ ] Updated build-list-backend.md
- [ ] Added examples to API_EXAMPLES.md
- [ ] Updated README.md (if needed)

### Quality Check
- [ ] All code examples tested
- [ ] Screenshots added (if applicable)
- [ ] Links verified
- [ ] Spelling/grammar checked

### Integration
- [ ] Referenced from other docs
- [ ] Cross-links added
- [ ] Table of contents updated
```

---

## Documentation Tools

### Markdown Linting
```bash
# Install markdownlint (optional)
npm install -g markdownlint-cli

# Check markdown files
markdownlint backend/**/*.md
```

### Link Checking
```bash
# Check for broken links (optional)
npm install -g markdown-link-check

# Run check
markdown-link-check backend/README.md
```

### API Documentation Generation
```bash
# Swagger UI is auto-generated from FastAPI
# Access at: http://localhost:8000/docs

# Generate OpenAPI JSON
curl http://localhost:8000/openapi.json > openapi.json
```

---

## Version Control for Documentation

### Commit Messages
```bash
# Good commit messages
docs: Add Phase 18 performance optimization guide
docs: Update API examples with new scan endpoint
docs: Fix typo in ENVIRONMENT_VARIABLES.md
docs: Update README with deployment instructions

# Bad commit messages
update docs
fixed stuff
changes
```

### Documentation PRs
- Keep documentation updates in the same PR as code changes
- For major doc updates, create separate PR for easier review
- Tag documentation PRs with `documentation` label

---

## Common Updates by File Type

### README.md Updates
**Trigger events:**
- New major feature
- Changed setup process
- New dependency requirement
- Changed deployment process
- Project milestone

### Phase Guide Updates
**Trigger events:**
- Bug fix in phase implementation
- Better approach discovered
- Dependency version change
- Configuration change

### API_EXAMPLES.md Updates
**Trigger events:**
- New endpoint
- Endpoint parameters changed
- Authentication method changed
- New response format

### TROUBLESHOOTING.md Updates
**Trigger events:**
- Common user issue discovered
- New error pattern identified
- Solution to frequent problem found

---

## Documentation Templates

### New Phase Guide Template
```markdown
# Phase X: [Phase Name] - Implementation Guide

## Overview
[Brief description of what this phase accomplishes]

## Prerequisites
- Phase X-1 completed
- Dependencies installed

## Implementation Steps

### X.1 [First Component]
[Implementation details]

### X.2 [Second Component]
[Implementation details]

## Testing
[How to test this phase]

## Common Issues
[Known issues and solutions]

## Next Steps
[What comes after this phase]
```

### API Endpoint Documentation Template
```python
"""
[Brief description]

**Request:**
```json
{
    "field": "value"
}
```

**Response:**
```json
{
    "result": "value"
}
```

**Errors:**
- 400: Validation error
- 401: Unauthorized
- 404: Not found

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/endpoint" \
     -H "Authorization: Bearer TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"field": "value"}'
```
"""
```

---

## Automation Opportunities

### Auto-generate from code
```python
# Use docstrings and type hints
# FastAPI automatically generates:
# - /docs (Swagger UI)
# - /redoc (ReDoc)
# - /openapi.json (OpenAPI schema)
```

### Documentation testing
```python
# Test that code examples in docs actually work
import doctest

def run_doc_tests():
    """Test documentation examples"""
    doctest.testmod()
```

---

## Summary

**Key principles:**
1. **Update docs with code** - Don't wait, update immediately
2. **Examples over explanations** - Show, don't just tell
3. **User perspective** - Write for users, not yourself
4. **Keep it current** - Outdated docs worse than no docs
5. **Review regularly** - Monthly documentation review

**Remember:**
- Good documentation saves time
- Examples should always work
- Links should never break
- Secrets should never leak
- Users should succeed

---

## Resources

- [Markdown Guide](https://www.markdownguide.org/)
- [FastAPI Documentation Best Practices](https://fastapi.tiangolo.com/tutorial/path-operation-configuration/)
- [Google Developer Documentation Style Guide](https://developers.google.com/style)
- [Write the Docs](https://www.writethedocs.org/)
