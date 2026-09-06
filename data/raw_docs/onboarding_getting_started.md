# Onboarding Guide — Getting Started with CloudScale

## Welcome to CloudScale
CloudScale is a cloud-native SaaS platform designed to help teams collaborate, automate workflows, and scale infrastructure. This guide walks you through the initial setup process.

## Step 1: Create Your Account
1. Visit [app.cloudscale.io](https://app.cloudscale.io) and click **Sign Up**.
2. Provide your work email address and create a strong password (minimum 12 characters, at least one uppercase, one digit, one symbol).
3. Verify your email via the confirmation link sent within 5 minutes of registration.
4. Complete your profile: add your full name, company name, and timezone.

## Step 2: Create Your First Workspace
Workspaces are isolated environments for your team. Each workspace has its own members, billing, and settings.
1. After login, click **+ New Workspace**.
2. Enter a workspace name (3–50 characters, alphanumeric and hyphens only).
3. Choose your subscription plan: Starter, Pro, or Enterprise.
4. Invite team members by entering their email addresses.

## Step 3: Install the CloudScale CLI
The CLI enables local development and CI/CD integrations.
```bash
# macOS / Linux
curl -sSL https://get.cloudscale.io/cli | bash

# Windows (PowerShell)
iwr -useb https://get.cloudscale.io/cli.ps1 | iex
```
After installation, authenticate:
```bash
cloudscale auth login
```

## Step 4: Connect Your First Integration
Navigate to **Settings > Integrations** to connect GitHub, GitLab, Slack, or Jira. OAuth-based integrations complete in under 2 minutes.

## Step 5: Set Up Your API Key
Go to **Settings > Security > API Keys** and click **Generate New Key**. Copy it immediately — it is shown only once. Store it in a password manager or secrets vault.

## Troubleshooting First-Time Setup
- **Email not received**: Check your spam folder; whitelist `noreply@cloudscale.io`.
- **CLI auth fails**: Ensure you are on the latest CLI version (`cloudscale --version`) and your network allows outbound HTTPS on port 443.
- **Workspace creation blocked**: Your organization may restrict workspace creation to admins only. Contact your CloudScale admin.

## Support
For onboarding help, email **onboarding@cloudscale.io** or visit our [Help Center](https://help.cloudscale.io).
