# Admin Dashboard Guide

## Admin Access

### Default Admin Credentials
- **Username:** `admin`
- **Password:** `admin123`
- **Admin URL:** http://127.0.0.1:8000/admin/

### Custom Portal Admin Panel (Recommended for day-to-day work)
- **URL:** http://127.0.0.1:8000/dashboard/admin-panel/
- **Who can access:** Logged-in users with staff/superuser privileges
- **What you can do:**
  - Approve, reject, or move license applications back to pending with one click
  - Process renewals (auto-extends expiry by 1 year)
  - Search by application ID, license number, MSE name, applicant username, or registration number
  - Filter by status or show only renewals
  - Review contact messages and mark them resolved/unresolved
  - See the latest notifications at a glance
- **Pro tip:** Use the `Admin Panel` link in the navigation bar (visible only to staff) for quick access.

### Creating a New Admin User

You can create a new admin user using the management command:

```bash
python manage.py create_admin --username your_username --email your_email@example.com --password your_password
```

Or use Django's built-in command:

```bash
python manage.py createsuperuser
```

## Admin Features

### 1. License Applications Management

**Location:** Admin Dashboard → License Applications

#### Features:
- **View all license applications** with detailed information
- **Approve applications** - Bulk approve selected applications
- **Reject applications** - Bulk reject selected applications
- **Mark as pending** - Reset applications to pending status
- **Filter by:**
  - Status (Pending, Approved, Rejected)
  - Business Type (Manufacturing, Service, Trading)
  - Renewal status
  - Issue date, Expiry date
  - Created date
  - License type
- **Search by:**
  - Application ID
  - License number
  - MSE name
  - Owner name
  - Applicant username/email
  - Registration number

#### How to Approve/Reject Applications:

1. Go to **Admin Dashboard** → **License Applications**
2. Select the applications you want to approve/reject (check the boxes)
3. Choose an action from the dropdown:
   - **Approve selected license applications**
   - **Reject selected license applications**
   - **Mark selected applications as pending**
4. Click **Go**
5. The applications will be updated and you'll see a confirmation message

#### Individual Application Editing:

1. Click on any application ID or license number to view details
2. You can edit:
   - Status (Pending, Approved, Rejected)
   - Issue date and Expiry date
   - License details
   - Remarks
   - Documents and certificates
3. Click **Save** to apply changes

### 2. User Management

**Location:** Admin Dashboard → Users

#### Features:
- View all users
- Create new users
- Edit user details
- View and edit user profiles inline
- Manage user permissions (staff, superuser, active status)

### 3. User Profiles

**Location:** Admin Dashboard → User Profiles

#### Features:
- View all user profiles
- Search by username, MSE name, registration number
- Filter by state and city
- Edit profile information

### 4. Contact Messages

**Location:** Admin Dashboard → Contact Messages

#### Features:
- View all contact messages
- Mark messages as resolved/unresolved (bulk actions)
- Search by name, email, subject, message content
- Filter by resolved status and date

### 5. Notifications

**Location:** Admin Dashboard → Notifications

#### Features:
- Create and manage notifications
- Activate/deactivate notifications
- View notification details

## Admin Actions Explained

### Approve Applications
- Changes status to "APPROVED"
- Sets issue date to today (if not set)
- Sets expiry date to 1 year from issue date (if not set)
- Sends email notification to applicant (if email backend is configured)

### Reject Applications
- Changes status to "REJECTED"
- Sends email notification to applicant (if email backend is configured)

### Mark as Pending
- Resets status to "PENDING"
- Useful for reviewing applications again

## Tips

1. **Bulk Operations:** You can select multiple applications and apply actions to all of them at once
2. **Filtering:** Use the filters on the right side to narrow down applications
3. **Search:** Use the search box to quickly find specific applications
4. **Remarks:** Always add remarks when rejecting applications to provide feedback to applicants
5. **Documents:** Check uploaded documents before approving applications

## Security Notes

- Change the default admin password in production
- Use strong passwords for admin accounts
- Only grant admin access to trusted users
- Regularly review and audit admin activities
