# Admin Setup Instructions

## Initialize Admin User

After setting up the backend and database, run the following command to create the default admin user:

```bash
cd Backend
python init_admin.py
```

This will create an admin user with the following credentials:
- **Name:** admin
- **Email:** admin@gmail.com
- **Password:** admin123

## Admin Features

Once logged in as admin, you can access the admin panel at `/admin` to:

1. **View All Users** - See a list of all registered users in the system
2. **Delete Users** - Remove users from the system (cannot delete your own admin account or other admin accounts)
3. **User Information** - View user details including:
   - User ID
   - Name
   - Email
   - Role (Admin/User)
   - Join Date

## API Endpoints

### Get All Users (Admin Only)
```
GET /api/admin/users
Authorization: Bearer <token>
```

### Delete User (Admin Only)
```
DELETE /api/admin/users/<user_id>
Authorization: Bearer <token>
```

## Security Notes

- Only users with `is_admin` flag set to 1 can access admin endpoints
- Admin cannot delete themselves or other admin accounts
- All admin actions require valid JWT authentication
- Database cascade deletes user-related data (posts, trades, ratings) when a user is deleted
