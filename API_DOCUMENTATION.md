# LogiCore API - User Management Documentation

## Overview

LogiCore API uses a unified user management system where all users are stored in a main `users` table with role-specific profile extensions. This design eliminates data duplication and provides a clean, scalable architecture.

## Base URL
```
http://localhost:8000/api/v1
```

## Authentication

All endpoints require authentication via Bearer token, except for the login endpoint.

### Get Bearer Token
```http
POST /auth/sign-in
```

**Request Body:**
```json
{
  "email": "main@eigencore.org",
  "password": "password123"
}
```

**Response:**
```json
{
  "accessToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "tokenType": "bearer"
}
```

---

## User Management Endpoints

### 1. List Users with Pagination and Filters

**Endpoint:** `GET /user/list`

**Description:** Retrieves a paginated list of all users with their respective profile data. Supports filtering by role and active status.

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip for pagination. Default: 0
- `limit` (integer, optional): Maximum number of records to return. Range: 1-1000, Default: 100
- `role` (string, optional): Filter by user role. Options: `client`, `employee`, `admin`
- `is_active` (boolean, optional): Filter by active status. Options: `true`, `false`

**Authorization:** Admin only

**Example Request:**
```bash
curl -X GET "http://localhost:8000/api/v1/user/list?skip=0&limit=10&role=client" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Example Response:**
```json
{
  "data": [
    {
      "user_id": "550e8400-e29b-41d4-a716-446655440000",
      "email": "cliente@empresa.com",
      "first_name": "Juan",
      "last_name": "Pérez",
      "phone": "492-133-03-29",
      "role": "client",
      "is_active": true,
      "created_at": "2023-12-01T10:30:00Z",
      "updated_at": "2023-12-01T10:30:00Z",
      "client_profile": {
        "company_name": "Mi Empresa SA",
        "tax_id": "RFC123456789",
        "billing_address": "Calle Principal #123, Ciudad",
        "created_at": "2023-12-01T10:30:00Z"
      },
      "employee_profile": null,
      "admin_profile": null
    },
    {
      "user_id": "550e8400-e29b-41d4-a716-446655440001",
      "email": "empleado@logicore.mx",
      "first_name": "María",
      "last_name": "García",
      "phone": "492-999-88-77",
      "role": "employee",
      "is_active": true,
      "created_at": "2023-12-01T11:00:00Z",
      "updated_at": "2023-12-01T11:00:00Z",
      "client_profile": null,
      "employee_profile": {
        "employee_id": "EMP001",
        "shift": "morning",
        "position": "warehouse",
        "created_at": "2023-12-01T11:00:00Z"
      },
      "admin_profile": null
    }
  ],
  "total": 15,
  "skip": 0,
  "limit": 10,
  "hasMore": true
}
```

---

### 2. Get User by ID

**Endpoint:** `GET /user/{user_id}`

**Description:** Retrieves a specific user by their UUID with complete profile data.

**Path Parameters:**
- `user_id` (UUID, required): The unique identifier of the user

**Authorization:** Admin can see any user, users can see their own profile

**Example Request:**
```bash
curl -X GET "http://localhost:8000/api/v1/user/550e8400-e29b-41d4-a716-446655440000" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Example Response:**
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "cliente@empresa.com",
  "first_name": "Juan",
  "last_name": "Pérez",
  "phone": "492-133-03-29",
  "role": "client",
  "is_active": true,
  "created_at": "2023-12-01T10:30:00Z",
  "updated_at": "2023-12-01T10:30:00Z",
  "client_profile": {
    "company_name": "Mi Empresa SA",
    "tax_id": "RFC123456789",
    "billing_address": "Calle Principal #123, Ciudad",
    "created_at": "2023-12-01T10:30:00Z"
  },
  "employee_profile": null,
  "admin_profile": null
}
```

---

### 3. Get Current User Profile

**Endpoint:** `GET /user/me`

**Description:** Returns the profile of the currently authenticated user with complete profile data.

**Authorization:** Any authenticated user

**Example Request:**
```bash
curl -X GET "http://localhost:8000/api/v1/user/me" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Example Response:** Same as Get User by ID

---

### 4. Create Client User

**Endpoint:** `POST /user/client`

**Description:** Creates a new user with client role and associated client profile. Automatically handles user creation and client profile setup in a single transaction.

**Authorization:** Admin only

**Request Body:**
```json
{
  "email": "cliente@empresa.com",
  "password": "secure123",
  "first_name": "Juan",
  "last_name": "Pérez",
  "phone": "492-133-03-29",
  "is_active": true,
  "client_profile": {
    "company_name": "Mi Empresa SA",
    "tax_id": "RFC123456789",
    "billing_address": "Calle Principal #123, Ciudad"
  }
}
```

**Request Body Fields:**
- `email` (string, required): Valid email address, must be unique
- `password` (string, required): User password (will be hashed)
- `first_name` (string, required): User's first name
- `last_name` (string, required): User's last name
- `phone` (string, optional): Contact phone number
- `is_active` (boolean, optional): Account status, default: true
- `client_profile` (object, required): Client-specific information
  - `company_name` (string, required): Company or business name
  - `tax_id` (string, optional): Tax ID, RFC, or similar business identifier
  - `billing_address` (string, optional): Complete billing address

**Example Request:**
```bash
curl -X POST "http://localhost:8000/api/v1/user/client" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "email": "cliente@empresa.com",
    "password": "secure123",
    "first_name": "Juan",
    "last_name": "Pérez",
    "phone": "492-133-03-29",
    "is_active": true,
    "client_profile": {
      "company_name": "Mi Empresa SA",
      "tax_id": "RFC123456789",
      "billing_address": "Calle Principal #123, Ciudad"
    }
  }'
```

**Success Response (201 Created):**
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "cliente@empresa.com",
  "first_name": "Juan",
  "last_name": "Pérez",
  "phone": "492-133-03-29",
  "role": "client",
  "is_active": true,
  "created_at": "2023-12-01T10:30:00Z",
  "updated_at": "2023-12-01T10:30:00Z",
  "client_profile": {
    "company_name": "Mi Empresa SA",
    "tax_id": "RFC123456789",
    "billing_address": "Calle Principal #123, Ciudad",
    "created_at": "2023-12-01T10:30:00Z"
  },
  "employee_profile": null,
  "admin_profile": null
}
```

**Error Response (400 Bad Request):**
```json
{
  "detail": "A user with this email already exists in the system."
}
```

---

### 5. Create Employee User

**Endpoint:** `POST /user/employee`

**Description:** Creates a new user with employee role and associated employee profile. Supports different employee positions and shifts.

**Authorization:** Admin only

**Request Body:**
```json
{
  "email": "empleado@logicore.mx",
  "password": "secure123",
  "first_name": "María",
  "last_name": "García",
  "phone": "492-999-88-77",
  "is_active": true,
  "employee_profile": {
    "employee_id": "EMP001",
    "shift": "morning",
    "position": "warehouse"
  }
}
```

**Request Body Fields:**
- `email` (string, required): Valid email address, must be unique
- `password` (string, required): User password (will be hashed)
- `first_name` (string, required): Employee's first name
- `last_name` (string, required): Employee's last name
- `phone` (string, optional): Contact phone number
- `is_active` (boolean, optional): Account status, default: true
- `employee_profile` (object, required): Employee-specific information
  - `employee_id` (string, optional): Internal employee identifier
  - `shift` (string, optional): Work shift (e.g., "morning", "afternoon", "night")
  - `position` (string, required): Employee position. Options: `warehouse`, `delivery`, `supervisor`

**Example Request:**
```bash
curl -X POST "http://localhost:8000/api/v1/user/employee" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "email": "empleado@logicore.mx",
    "password": "secure123",
    "first_name": "María",
    "last_name": "García",
    "phone": "492-999-88-77",
    "is_active": true,
    "employee_profile": {
      "employee_id": "EMP001",
      "shift": "morning",
      "position": "warehouse"
    }
  }'
```

**Success Response (201 Created):**
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440001",
  "email": "empleado@logicore.mx",
  "first_name": "María",
  "last_name": "García",
  "phone": "492-999-88-77",
  "role": "employee",
  "is_active": true,
  "created_at": "2023-12-01T11:00:00Z",
  "updated_at": "2023-12-01T11:00:00Z",
  "client_profile": null,
  "employee_profile": {
    "employee_id": "EMP001",
    "shift": "morning",
    "position": "warehouse",
    "created_at": "2023-12-01T11:00:00Z"
  },
  "admin_profile": null
}
```

---

### 6. Create Admin User

**Endpoint:** `POST /user/admin`

**Description:** Creates a new user with admin role and associated admin profile. Admin users have full system access.

**Authorization:** Admin only

**Request Body:**
```json
{
  "email": "admin2@logicore.mx",
  "password": "secure123",
  "first_name": "Carlos",
  "last_name": "Ruiz",
  "phone": "492-111-22-33",
  "is_active": true
}
```

**Request Body Fields:**
- `email` (string, required): Valid email address, must be unique
- `password` (string, required): User password (will be hashed)
- `first_name` (string, required): Admin's first name
- `last_name` (string, required): Admin's last name
- `phone` (string, optional): Contact phone number
- `is_active` (boolean, optional): Account status, default: true
- `admin_profile` (object, optional): Admin-specific information (currently minimal)

**Example Request:**
```bash
curl -X POST "http://localhost:8000/api/v1/user/admin" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "email": "admin2@logicore.mx",
    "password": "secure123",
    "first_name": "Carlos",
    "last_name": "Ruiz",
    "phone": "492-111-22-33",
    "is_active": true
  }'
```

**Success Response (201 Created):**
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440002",
  "email": "admin2@logicore.mx",
  "first_name": "Carlos",
  "last_name": "Ruiz",
  "phone": "492-111-22-33",
  "role": "admin",
  "is_active": true,
  "created_at": "2023-12-01T12:00:00Z",
  "updated_at": "2023-12-01T12:00:00Z",
  "client_profile": null,
  "employee_profile": null,
  "admin_profile": {
    "created_at": "2023-12-01T12:00:00Z"
  }
}
```

---

### 7. Update User

**Endpoint:** `PUT /user/{user_id}`

**Description:** Updates an existing user and their role-specific profile. The system automatically detects the user's role and applies the appropriate update logic.

**Path Parameters:**
- `user_id` (UUID, required): The unique identifier of the user to update

**Authorization:** Admin only

**Request Body (Client User Update):**
```json
{
  "first_name": "Juan Carlos",
  "phone": "492-555-66-77",
  "is_active": true,
  "client_profile": {
    "company_name": "Mi Empresa SA - Actualizada",
    "billing_address": "Nueva Dirección #456"
  }
}
```

**Request Body (Employee User Update):**
```json
{
  "phone": "492-888-99-00",
  "employee_profile": {
    "shift": "afternoon",
    "position": "delivery"
  }
}
```

**Request Body Fields:**
- All user fields are optional in updates
- Profile fields are optional and will only update provided fields
- Email uniqueness is validated if email is being updated
- Password will be hashed if provided

**Example Request:**
```bash
curl -X PUT "http://localhost:8000/api/v1/user/550e8400-e29b-41d4-a716-446655440000" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "first_name": "Juan Carlos",
    "phone": "492-555-66-77",
    "client_profile": {
      "company_name": "Mi Empresa SA - Actualizada",
      "billing_address": "Nueva Dirección #456"
    }
  }'
```

**Success Response (200 OK):**
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "cliente@empresa.com",
  "first_name": "Juan Carlos",
  "last_name": "Pérez",
  "phone": "492-555-66-77",
  "role": "client",
  "is_active": true,
  "created_at": "2023-12-01T10:30:00Z",
  "updated_at": "2023-12-01T15:45:00Z",
  "client_profile": {
    "company_name": "Mi Empresa SA - Actualizada",
    "tax_id": "RFC123456789",
    "billing_address": "Nueva Dirección #456",
    "created_at": "2023-12-01T10:30:00Z"
  },
  "employee_profile": null,
  "admin_profile": null
}
```

**Error Response (404 Not Found):**
```json
{
  "detail": "User not found"
}
```

**Error Response (400 Bad Request):**
```json
{
  "detail": "A user with this email already exists in the system."
}
```

---

### 8. Delete User

**Endpoint:** `DELETE /user/{user_id}`

**Description:** Permanently deletes a user and their associated profile. This operation cascades to remove the role-specific profile automatically.

**Path Parameters:**
- `user_id` (UUID, required): The unique identifier of the user to delete

**Authorization:** Admin only

**Safety Features:**
- Prevents admins from deleting their own account
- Cascades deletion to role-specific profiles
- Returns error if user doesn't exist

**Example Request:**
```bash
curl -X DELETE "http://localhost:8000/api/v1/user/550e8400-e29b-41d4-a716-446655440000" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Success Response (200 OK):**
```json
{
  "message": "User deleted successfully"
}
```

**Error Response (404 Not Found):**
```json
{
  "detail": "User not found"
}
```

**Error Response (400 Bad Request):**
```json
{
  "detail": "Cannot delete your own user account"
}
```

---

## Error Responses

All endpoints may return the following common error responses:

### Authentication Errors

**401 Unauthorized:**
```json
{
  "detail": "Could not validate credentials"
}
```

**403 Forbidden:**
```json
{
  "detail": "Not enough permissions"
}
```

### Validation Errors

**422 Unprocessable Entity:**
```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

---

## Employee Positions

The system supports three employee positions:

| Position | Description |
|----------|-------------|
| `warehouse` | Warehouse operators handling inventory, picking, packing |
| `delivery` | Delivery drivers and logistics personnel |
| `supervisor` | Supervisors overseeing operations |

---

## Data Flow

1. **User Creation**: All users start with basic information in the `users` table
2. **Profile Extension**: Based on role, a corresponding profile record is created
3. **Unified Queries**: The API automatically joins profile data for complete user information
4. **Role-Based Updates**: Updates are routed to appropriate handlers based on user role
5. **Cascade Deletion**: Removing a user automatically removes their profile

---

## Integration Examples

### Frontend React Hook Example

```typescript
// Get paginated clients
const { data: clients } = useSWR(
  '/api/v1/user/list?role=client&skip=0&limit=10',
  fetcher
);

// Access data
const clientList = clients?.data || [];
const hasMore = clients?.hasMore || false;

// Each client has profile data
clientList.forEach(client => {
  console.log(client.client_profile.company_name);
});
```

### Creating Users Programmatically

```javascript
// Create client
const clientData = {
  email: "newclient@company.com",
  password: "secure123",
  first_name: "John",
  last_name: "Doe",
  client_profile: {
    company_name: "Acme Corp",
    tax_id: "TAX123456"
  }
};

const response = await fetch('/api/v1/user/client', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${token}`
  },
  body: JSON.stringify(clientData)
});
```

This unified system provides a clean, scalable approach to user management with role-based profiles while maintaining data integrity and avoiding duplication.