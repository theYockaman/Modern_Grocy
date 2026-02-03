# Authentication & Location Management

## Overview

Modern Grocy now includes a comprehensive authentication system with user tracking and hierarchical location management. This allows multiple users to share the same Grocy instance while tracking who creates and modifies records.

## Features

### 1. User Authentication
- **Login System**: Beautiful login page with user and location selection
- **Session Management**: Secure session-based authentication
- **Remember Me**: Optional persistent login via localStorage
- **User Tracking**: All actions are tracked by user ID in the session
- **Auto-redirect**: Unauthenticated users are automatically redirected to login

### 2. Hierarchical Location Management
- **Parent-Child Relationships**: Organize locations in a tree structure
  - Example: House → Freezer, Cupboard, Pantry
  - Example: Garage → Shelf 1, Shelf 2, Workbench
- **Unlimited Depth**: Support for multiple levels of nesting
- **Visual Tree Display**: Expandable/collapsible location hierarchy
- **Location Attributes**:
  - Name (required)
  - Description (optional)
  - Parent Location (optional, null for root locations)
  - Freezer Flag (for frozen storage identification)

### 3. Location CRUD Operations
- **Create**: Add new locations at any level
- **Read**: View all locations in hierarchical tree
- **Update**: Edit location name, description, parent, freezer flag
- **Delete**: Remove locations (cascades to children with confirmation)

## User Interface

### Login Page (`/login`)
- Select user from dropdown (populated from Grocy users)
- Select default location
- Remember me checkbox for persistent login
- Modern gradient design with animations

### Location Management Page (`/locations`)
- Tree view of all locations
- Visual hierarchy with indentation
- Badges showing:
  - Freezer locations (❄️)
  - Number of sub-locations
- Actions per location:
  - Edit: Modify location details
  - Delete: Remove location and children
- Add Location button to create new locations

### Navigation Updates
- Added "📍 Locations" link in header
- User info display showing:
  - Current user name
  - Current default location
  - Logout button

## API Endpoints

### Authentication
```
POST /api/auth/login
Body: {
  "user_id": 1,
  "location_id": 2,
  "remember": true
}
Response: {
  "success": true,
  "user_id": 1,
  "user_name": "admin",
  "location_id": 2,
  "location_name": "Fridge"
}
```

```
POST /api/auth/logout
Response: { "success": true }
```

```
GET /api/auth/current
Response: {
  "authenticated": true,
  "user_id": 1,
  "user_name": "admin",
  "location_id": 2,
  "location_name": "Fridge"
}
```

```
GET /api/users
Response: [
  {
    "id": 1,
    "username": "admin",
    "display_name": "admin",
    "first_name": null,
    "last_name": null
  }
]
```

### Location Management
```
GET /api/locations
Response: [
  {
    "id": 1,
    "name": "House",
    "description": "Main house",
    "parent_id": null,
    "is_freezer": 0,
    "active": 1
  },
  {
    "id": 2,
    "name": "Freezer",
    "description": "Kitchen freezer",
    "parent_id": 1,
    "is_freezer": 1,
    "active": 1
  }
]
```

```
GET /api/locations/hierarchy
Response: {
  "locations": [...],
  "hierarchy": {
    "root": [1, 3],
    "1": [2, 4, 5],
    "3": [6]
  }
}
```

```
POST /api/locations
Body: {
  "name": "Pantry",
  "description": "Kitchen pantry",
  "parent_id": 1,
  "is_freezer": 0
}
Response: { "created_object_id": 7 }
```

```
PUT /api/locations/{id}
Body: {
  "name": "Updated Name",
  "description": "Updated description",
  "parent_id": 1,
  "is_freezer": 0
}
Response: { success: true }
```

```
DELETE /api/locations/{id}
Response: {
  "success": true,
  "deleted_count": 3
}
```

## Database Schema

### Locations Table Modification
The migration script adds a `parent_id` column to the Grocy locations table:

```sql
ALTER TABLE locations 
ADD COLUMN parent_id INTEGER 
REFERENCES locations(id) ON DELETE CASCADE
```

This allows:
- Self-referencing foreign key
- Hierarchical relationships
- Cascade deletion of children when parent is deleted

## Setup Instructions

### 1. Run Database Migration
Before using location hierarchy features, run the migration script:

```bash
# Set the Grocy database path
export GROCY_DB_PATH=/var/www/data/grocy.db

# Run migration
python migrate_db.py
```

The script will:
- Create a backup of your database
- Add the `parent_id` column if it doesn't exist
- Preserve all existing data

### 2. Restart the Application
```bash
docker-compose down
docker-compose up -d
```

### 3. First Login
1. Navigate to `http://localhost:5000/login`
2. Select your user (e.g., "admin")
3. Select a default location
4. Click "Sign In"

## Usage Examples

### Creating Hierarchical Locations

**Example 1: House with Kitchen Storage**
1. Create "House" (no parent)
2. Create "Kitchen" (parent: House)
3. Create "Fridge" (parent: Kitchen, freezer: unchecked)
4. Create "Freezer" (parent: Kitchen, freezer: checked)
5. Create "Pantry" (parent: Kitchen)

**Example 2: Multi-Level Garage**
1. Create "Garage" (no parent)
2. Create "Shelving Unit" (parent: Garage)
3. Create "Shelf 1" (parent: Shelving Unit)
4. Create "Shelf 2" (parent: Shelving Unit)
5. Create "Workbench" (parent: Garage)

### Moving Locations
To move a location to a different parent:
1. Click "Edit" on the location
2. Change the "Parent Location" dropdown
3. Click "Save Location"

Note: You cannot make a location its own descendant (prevents circular references)

### Deleting Locations
When deleting a location with children:
1. Click "Delete" on the parent location
2. Confirm the action (shows count of affected locations)
3. All children are deleted recursively

## Security Features

- **Session-based Authentication**: Secure server-side sessions
- **HTTP-Only Cookies**: Prevents XSS attacks on session cookies
- **CSRF Protection**: SameSite cookie policy
- **Login Required Decorator**: Protects all sensitive routes
- **Auto-redirect**: Unauthenticated users can't access protected pages

## Session Configuration

Flask session settings in `app/__init__.py`:
- **Lifetime**: 30 days (when "remember me" is checked)
- **Secure**: Should be True in production with HTTPS
- **HTTPOnly**: True (prevents JavaScript access)
- **SameSite**: Lax (CSRF protection)

## User Tracking

Every authenticated session stores:
- `user_id`: Current user's ID from Grocy
- `user_name`: Display name of the user
- `location_id`: User's default location
- `location_name`: Name of default location

This information can be used to:
- Track who created/modified records
- Filter inventory by location
- Audit changes

## Future Enhancements

Potential additions:
- [ ] Add `created_by` and `updated_by` fields to products/stock
- [ ] Location-based inventory filtering
- [ ] User permissions and roles
- [ ] Location capacity/size tracking
- [ ] Temperature monitoring for freezers
- [ ] Location history/audit log

## Troubleshooting

### Cannot Login
- Check that Grocy is running (`http://localhost:9283`)
- Verify `GROCY_API_KEY` in environment
- Check browser console for errors

### Locations Not Displaying
- Ensure migration script ran successfully
- Check database has `parent_id` column
- Verify locations exist in Grocy

### Session Expires Too Quickly
- Check `PERMANENT_SESSION_LIFETIME` config
- Ensure "Remember me" is checked
- Clear browser cookies and try again

### Cannot Create Sub-Location
- Verify parent location exists
- Check for circular reference attempts
- Review browser console for errors

## Technical Details

### Files Modified
- `templates/login.html` - New login page
- `templates/locations.html` - New location management page
- `templates/base.html` - Added user info and locations link
- `app/routes.py` - Added auth and location routes
- `app/grocy_api.py` - Added user and location methods
- `app/__init__.py` - Added session configuration
- `migrate_db.py` - Database migration script

### Dependencies
No additional dependencies required. Uses built-in Flask session management.

### Browser Storage
- **localStorage**: Stores remembered user ID and location ID
- **sessionStorage**: Not used (server-side sessions preferred)
- **Cookies**: Stores Flask session ID only

## Testing

### Manual Testing Checklist
- [ ] Login with valid user
- [ ] Login redirects to home page
- [ ] User info displays in header
- [ ] Cannot access pages without login
- [ ] Logout works correctly
- [ ] Remember me persists across browser restarts
- [ ] Create root location
- [ ] Create child location
- [ ] Edit location
- [ ] Delete location without children
- [ ] Delete location with children (cascade)
- [ ] Cannot create circular reference
- [ ] Location tree displays correctly
- [ ] Expand/collapse works

## Support

For issues or questions:
1. Check Grocy API is accessible
2. Review browser console for errors
3. Check Docker logs: `docker-compose logs -f modern-grocy`
4. Verify database migration completed
