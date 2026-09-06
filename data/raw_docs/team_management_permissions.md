# Team Management & Permissions

## User Roles and Permissions

CloudScale uses a role-based access control (RBAC) system with four roles:

| Role | Description |
|------|-------------|
| **Owner** | Full control: billing, member management, workspace deletion. Maximum 2 per workspace. |
| **Admin** | Manage members, integrations, and settings. Cannot delete the workspace or change billing. |
| **Member** | Standard access: create and manage resources within the workspace. |
| **Viewer** | Read-only access to all workspace resources. Cannot create or modify anything. |

## Inviting Team Members
1. Go to **Settings > Members > Invite Members**.
2. Enter the email address(es) of users to invite (comma-separated for bulk invites).
3. Select their role: Admin, Member, or Viewer.
4. Click **Send Invites**. Recipients receive an invitation email valid for 7 days.

## Removing Members
Only Owners and Admins can remove members. Navigate to **Settings > Members**, find the user, click the **⋯** menu, and select **Remove from Workspace**. Removed members immediately lose access. Their data remains until explicitly deleted.

## Transferring Workspace Ownership
1. Both the current Owner and the new Owner must have 2FA enabled.
2. The current Owner goes to **Settings > Workspace > Transfer Ownership**.
3. Enter the new Owner's email address and confirm with your password.
4. The new Owner receives a confirmation email and must accept within 24 hours.

## Team Member Limits by Plan
- **Starter**: Up to 5 members
- **Pro**: Up to 25 members
- **Enterprise**: Unlimited members

## SSO and Directory Sync
Enterprise plan users can configure SAML 2.0 SSO via **Settings > Security > Single Sign-On**. CloudScale supports Okta, Azure AD, Google Workspace, and OneLogin. Directory sync (SCIM) automatically provisions and deprovisions users from your identity provider.

## Audit Logs
All member changes (invites, role changes, removals) are logged in **Settings > Audit Logs**. Logs are retained for 90 days on Pro and indefinitely on Enterprise.

## Troubleshooting
- **Invitation not received**: Verify the email address is correct. Resend from Settings > Members > Pending Invitations.
- **Cannot assign Owner role**: Owner slots are limited to 2. Remove an existing Owner first.
- **SSO login fails**: Confirm the SAML IdP metadata URL is current. Rotate the SSO certificate if expired.
