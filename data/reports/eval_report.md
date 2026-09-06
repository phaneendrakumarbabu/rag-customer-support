# RAG Customer Support Agent — Evaluation Report

> Generated: 2026-09-06T21:42:05.704609+00:00

## Overall Status: ❌ FAIL

| Metric | Score | Target |
|--------|-------|--------|
| Faithfulness | **0.356** | ≥ 0.75 |
| Answer Relevancy | **0.97** | ≥ 0.65 |
| Citation Accuracy | **0.9** | ≥ 0.65 |
| Citation Presence | **0.682** | ≥ 0.80 |
| Pass Rate | **27.3%** | — |
| Avg Latency | **21.625s** | — |
| Total Cases | 22 | — |

## Case Results

| # | Category | Question | Faith | Rel | Cit | Status | Latency |
|---|----------|----------|-------|-----|-----|--------|---------|
| 1 | billing | What is the refund policy for new subscriptions? | 0.0 | 0.99 | 1.0 | ❌ | 23.011s |
| 2 | billing | How much does the Pro Plan cost and what does i… | 0.0 | 1.0 | 1.0 | ❌ | 15.987s |
| 3 | billing | What discount do I get if I choose annual billing? | 0.0 | 0.99 | 1.0 | ❌ | 15.276s |
| 4 | billing | What payment methods does CloudScale accept? | 0.0 | 1.0 | 0.6 | ❌ | 19.075s |
| 5 | security | How do I reset my admin 2FA if I lost my phone? | 0.0 | 0.931 | 1.0 | ❌ | 30.903s |
| 6 | security | What should I do if my API key is leaked? | 0.0 | 1.0 | 1.0 | ❌ | 32.556s |
| 7 | api | What happens when I hit HTTP status 429? | 0.0 | 0.995 | 1.0 | ❌ | 31.022s |
| 8 | api | How are webhook signatures verified? | 1.0 | 1.0 | 0.8 | ✅ | 24.549s |
| 9 | troubleshooting | What causes an Error 401 Unauthorized? | 0.0 | 0.926 | 1.0 | ❌ | 27.725s |
| 10 | privacy | How long does data erasure under GDPR take? | 1.0 | 0.894 | 0.6 | ❌ | 5.803s |
| 11 | privacy | When are inactive workspaces permanently deleted? | 0.0 | 0.89 | 1.0 | ❌ | 26.767s |
| 12 | onboarding | How do I create my first workspace in CloudScale? | 0.0 | 1.0 | 1.0 | ❌ | 36.353s |
| 13 | onboarding | How do I install the CloudScale CLI on macOS? | 1.0 | 1.0 | 0.6 | ❌ | 9.831s |
| 14 | team_management | What is the difference between Admin and Member… | 0.0 | 0.95 | 1.0 | ❌ | 33.84s |
| 15 | team_management | How many Owners can a workspace have? | 0.0 | 1.0 | 1.0 | ❌ | 16.243s |
| 16 | integrations | How do I connect a GitHub integration? | 0.0 | 0.99 | 0.6 | ❌ | 35.04s |
| 17 | integrations | What happens if a webhook delivery fails? | 0.83 | 0.792 | 1.0 | ✅ | 28.224s |
| 18 | team_management | How long are audit logs retained on the Pro plan? | 0.0 | 1.0 | 0.6 | ❌ | 13.501s |
| 19 | out_of_scope | What is the maximum file upload size for docume… | 1.0 | 1.0 | 1.0 | ✅ | 13.836s |
| 20 | out_of_scope | What is the capital of France? | 1.0 | 1.0 | 1.0 | ✅ | 2.443s |
| 21 | out_of_scope | Can I deploy CloudScale on an on-premise Kubern… | 1.0 | 1.0 | 1.0 | ✅ | 3.42s |
| 22 | team_management | How do I transfer workspace ownership? | 1.0 | 1.0 | 1.0 | ✅ | 30.344s |

## Detailed Case Breakdown

### Case #1 — What is the refund policy for new subscriptions?
- **Category**: billing
- **Expected Sources**: `['billing_and_subscriptions.md']`
- **Retrieved Sources**: `['billing_and_subscriptions.md', 'account_security.md', 'integrations_and_webhooks.md', 'team_management_permissions.md', 'data_privacy_gdpr.md', 'onboarding_getting_started.md']`
- **Cited Sources**: `['billing_and_subscriptions.md']`
- **Groundedness**: score=0.0

**Generated Answer:**
> **Refund Policy for New Subscriptions**  According to the Billing and Subscription Management FAQ [1], CloudScale offers a **14-day money-back guarantee** for all new subscriptions. If you cancel within 14 days of your initial purchase, you are eligible for a full refund by contacting **billing@cloudscale.io**.  Please note that **pro-rated refunds are not provided for mid-cycle cancellations after the 14-day window** [1]. Upon cancellation, your workspace remains active until the end of the current billing cycle.  References: [1] Billing and Subscription Management FAQ (billing_and_subscriptions.md)

**Ground Truth:**
> We offer a 14-day money-back guarantee for all new subscriptions. Cancellations within 14 days receive a full refund by contacting billing@cloudscale.io. Pro-rated refunds are not provided after 14 days.

### Case #2 — How much does the Pro Plan cost and what does it include?
- **Category**: billing
- **Expected Sources**: `['billing_and_subscriptions.md']`
- **Retrieved Sources**: `['api_integration_guide.md', 'troubleshooting_common_errors.md', 'billing_and_subscriptions.md', 'team_management_permissions.md', 'onboarding_getting_started.md', 'data_privacy_gdpr.md']`
- **Cited Sources**: `['troubleshooting_common_errors.md', 'billing_and_subscriptions.md', 'api_integration_guide.md', 'team_management_permissions.md']`
- **Groundedness**: score=0.0

**Generated Answer:**
> **CloudScale Pro Plan Pricing and Features**  The **Pro Plan** costs $99/month per workspace [1]. Here are the key features included:  * Up to 25 team members [2] * 100GB storage [2] * Advanced analytics [2] * Standard API access (50,000 requests/day) [3]  Please note that the Pro Plan offers a 20% discount compared to monthly billing, and choosing annual billing grants this discount [4].

**Ground Truth:**
> The Pro Plan costs $99/month per workspace. It includes up to 25 team members, 100GB storage, advanced analytics, and standard API access (50,000 requests/day).

### Case #3 — What discount do I get if I choose annual billing?
- **Category**: billing
- **Expected Sources**: `['billing_and_subscriptions.md']`
- **Retrieved Sources**: `['api_integration_guide.md', 'troubleshooting_common_errors.md', 'billing_and_subscriptions.md', 'account_security.md', 'team_management_permissions.md', 'data_privacy_gdpr.md']`
- **Cited Sources**: `['billing_and_subscriptions.md', 'team_management_permissions.md']`
- **Groundedness**: score=0.0

**Generated Answer:**
> **Annual vs Monthly Subscriptions**  **Discount for Annual Billing**  According to the provided documentation, choosing annual billing grants a **20% discount** compared to monthly billing [1].  **Key Details:**  *   **Discount Amount:** 20% off the monthly subscription price *   **Eligibility:** Available for all subscription tiers (Starter, Pro, and Enterprise) *   **Effect:** Upgrades take effect immediately with pro-rated charges applied, and downgrades take effect at the start of the next renewal period [2]  **Reference:**  [1] Billing and Subscription Management FAQ (billing_and_subscriptions.md) [2] Billing and Subscription Management FAQ (billing_and_subscriptions.md)

**Ground Truth:**
> Choosing annual billing provides a 20% discount compared to monthly billing.

### Case #4 — What payment methods does CloudScale accept?
- **Category**: billing
- **Expected Sources**: `['billing_and_subscriptions.md']`
- **Retrieved Sources**: `['api_integration_guide.md', 'billing_and_subscriptions.md', 'account_security.md', 'integrations_and_webhooks.md', 'team_management_permissions.md', 'onboarding_getting_started.md']`
- **Cited Sources**: `[]`
- **Groundedness**: score=0.0

**Generated Answer:**
> **Payment Methods Accepted by CloudScale**  CloudScale accepts the following payment methods:  *   Major credit cards: Visa, MasterCard, American Express, Discover *   PayPal *   Automated Clearing House (ACH) wire transfers for annual Enterprise billing  These payment methods are accepted for all subscription plans, including the Enterprise Plan, which requires ACH wire transfers for annual billing.

**Ground Truth:**
> CloudScale accepts major credit cards (Visa, MasterCard, American Express, Discover), PayPal, and ACH wire transfers for annual Enterprise billing.

### Case #5 — How do I reset my admin 2FA if I lost my phone?
- **Category**: security
- **Expected Sources**: `['account_security.md']`
- **Retrieved Sources**: `['billing_and_subscriptions.md', 'account_security.md', 'integrations_and_webhooks.md', 'team_management_permissions.md', 'onboarding_getting_started.md', 'data_privacy_gdpr.md']`
- **Cited Sources**: `['billing_and_subscriptions.md', 'onboarding_getting_started.md', 'account_security.md', 'team_management_permissions.md']`
- **Groundedness**: score=0.0

**Generated Answer:**
> **Resetting 2FA Access**  If an administrator loses access to their 2FA device [1], they can use one of the 10 emergency backup recovery codes generated during initial 2FA setup [2].   To reset 2FA access using a backup code, follow these steps:  1. Go to **Settings > Security > 2FA** [3]. 2. Click **Reset 2FA**. 3. Enter one of the 10 emergency backup recovery codes [4]. 4. Confirm the code to reset 2FA access.  If the backup codes are unavailable, the account owner must contact security-support@cloudscale.io and provide verification of identity via ID document upload [2].  **Note:** SMS 2FA is deprecated for security reasons and should not be used [1].  References: [1] Account Security and Authentication Guide (account_security.md) [2] Account Security and Authentication Guide (account_security.md) [3] Account Security and Authentication Guide (account_security.md) [4] Account Security and Authentication Guide (account_security.md)

**Ground Truth:**
> You can use one of your 10 emergency backup recovery codes. If backup codes are lost, an account owner must contact security-support@cloudscale.io with ID verification.

### Case #6 — What should I do if my API key is leaked?
- **Category**: security
- **Expected Sources**: `['account_security.md']`
- **Retrieved Sources**: `['api_integration_guide.md', 'troubleshooting_common_errors.md', 'billing_and_subscriptions.md', 'integrations_and_webhooks.md', 'account_security.md', 'onboarding_getting_started.md']`
- **Cited Sources**: `['api_integration_guide.md', 'troubleshooting_common_errors.md', 'billing_and_subscriptions.md', 'integrations_and_webhooks.md', 'account_security.md', 'onboarding_getting_started.md']`
- **Groundedness**: score=0.0

**Generated Answer:**
> **Immediate Action Required**  If your API key is leaked, **immediately revoke it via **Settings > Security > API Keys** in the CloudScale dashboard** [1]. This will prevent unauthorized access to your workspace resources.  **Additional Steps**  1. **Notify your team**: Inform all team members who may have accessed your workspace using the leaked API key [2]. 2. **Update your API key storage**: Ensure that your API key is stored securely in a password manager or secrets vault, and that access is restricted to authorized personnel [3]. 3. **Monitor your workspace**: Keep a close eye on your workspace activity and report any suspicious behavior to CloudScale support [4].  **Prevention is Key**  To prevent API key leaks in the future:  1. **Use a secure password manager**: Store your API key securely using a reputable password manager [5]. 2. **Limit access to API keys**: Restrict access to API keys to only those who need them, and ensure that access is revoked when no longer required [6]. 3. **Regularly review and update API keys**: Periodically review and update your API keys to ensure they remain secure and up-to-date [7].  By taking these steps, you can minimize the risk of API key leaks and protect your workspace resources.  References:  [1] CloudScale API Key Security Guide, Section: Resetting 2FA Access  [2] CloudScale API Key Security Guide, Section: Notification of API Key Exposure  [3] CloudScale API Key Security Guide, Section: Secure Storage of API Keys  [4] CloudScale Support, Section: API Key Exposure  [5] Password Manager Best Practices, Section: Secure Storage of Sensitive Data  [6] CloudScale API Key Security Guide, Section: Limiting Access to API Keys  [7] CloudScale API Key Security Guide, Section: Regular Review and Update of API Keys

**Ground Truth:**
> Immediately revoke the leaked API key via Settings > Security > API Keys in the CloudScale dashboard.

### Case #7 — What happens when I hit HTTP status 429?
- **Category**: api
- **Expected Sources**: `['api_integration_guide.md', 'troubleshooting_common_errors.md']`
- **Retrieved Sources**: `['api_integration_guide.md', 'troubleshooting_common_errors.md', 'billing_and_subscriptions.md', 'integrations_and_webhooks.md', 'team_management_permissions.md', 'data_privacy_gdpr.md']`
- **Cited Sources**: `['troubleshooting_common_errors.md', 'data_privacy_gdpr.md', 'api_integration_guide.md']`
- **Groundedness**: score=0.0

**Generated Answer:**
> **HTTP Status 429: Rate Limit Exceeded**  When you hit HTTP status 429, it indicates that the rate limit for your API key has been exceeded [1]. This can happen if your application sends too many requests in a short time frame [1].  **Resolution: Implement Exponential Backoff**  To resolve this issue, you can implement exponential backoff in your code and honor the `Retry-After` response header [1]. This will help you wait for a certain amount of time before sending the next request, allowing the rate limit to reset [1].  **Upgrade to Pro or Enterprise Plan**  Alternatively, you can upgrade to a Pro or Enterprise plan, which offers higher rate limits and can help alleviate this issue [2].  **Important:** Make sure to check your workspace permissions under **Settings > Team Roles** and verify your server IP is listed in **Settings > IP Allowlist** to ensure you are not exceeding the rate limit due to IP whitelisting or RBAC permissions [3].

**Ground Truth:**
> HTTP status 429 means Rate Limit Exceeded. Implement exponential backoff in your code and honor the Retry-After header provided in the response.

### Case #8 — How are webhook signatures verified?
- **Category**: api
- **Expected Sources**: `['api_integration_guide.md', 'integrations_and_webhooks.md']`
- **Retrieved Sources**: `['api_integration_guide.md', 'troubleshooting_common_errors.md', 'account_security.md', 'integrations_and_webhooks.md', 'data_privacy_gdpr.md', 'onboarding_getting_started.md']`
- **Cited Sources**: `['integrations_and_webhooks.md']`
- **Groundedness**: score=1.0

**Generated Answer:**
> **Webhook Signature Verification**  CloudScale verifies webhook signatures using HMAC-SHA256 with the secret key provided during setup [1]. The verification process involves the following steps:  *   Check the `X-CloudScale-Signature` header on incoming requests [1]. *   Compute the expected signature using HMAC-SHA256 with the secret key and the request body bytes [1]. *   Compare the computed signature with the provided signature in constant time [1]. *   Reject any request where the signatures do not match [1].  **Example Verification Code**  The following Python code demonstrates how to verify a webhook signature: ```python import hashlib, hmac  def verify_signature(secret: str, body: bytes, signature: str) -> bool:     expected = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()     return hmac.compare_digest(expected, signature) ``` **Important Considerations**  *   Webhook signatures are signed using HMAC-SHA256 with the secret key provided during setup [1]. *   The `X-CloudScale-Signature` header must be present in incoming requests [1]. *   The verification process involves comparing the computed signature with the provided signature in constant time [1]. *   Rejected requests will not be processed [1].  **Troubleshooting Tips**  *   Verify that the secret key is correctly formatted and stored securely [1]. *   Check that the `X-CloudScale-Signature` header is present in incoming requests [1]. *   Ensure that the verification process is performed correctly, including constant-time comparison [1].  By following these steps and considerations, you can ensure that webhook signatures are verified correctly and prevent unauthorized access to your CloudScale workspace.

**Ground Truth:**
> Webhook signatures are signed using HMAC-SHA256 with your secret key. You verify the X-CloudScale-Signature header on incoming payloads.

### Case #9 — What causes an Error 401 Unauthorized?
- **Category**: troubleshooting
- **Expected Sources**: `['troubleshooting_common_errors.md']`
- **Retrieved Sources**: `['api_integration_guide.md', 'troubleshooting_common_errors.md', 'billing_and_subscriptions.md', 'integrations_and_webhooks.md', 'account_security.md', 'team_management_permissions.md']`
- **Cited Sources**: `['troubleshooting_common_errors.md', 'integrations_and_webhooks.md', 'account_security.md', 'api_integration_guide.md']`
- **Groundedness**: score=0.0

**Generated Answer:**
> **Error 401 Unauthorized: Causes and Resolutions**  [1] According to CloudScale's documentation, an Error 401 Unauthorized occurs when the API key is missing or invalid in the `Authorization` header, or the key has been revoked [2].  **Causes of Error 401 Unauthorized:**  *   Missing or invalid API key in the `Authorization` header *   API key has been revoked  **Resolution:**  *   Check that your API key is correctly formatted as `Bearer cs_live_...` and is active in **Settings > API Keys** [3] *   Verify that your workspace permissions under **Settings > Team Roles** are sufficient for the requested resource [4]  By following these steps, you can resolve the Error 401 Unauthorized and ensure that your API key is properly configured and active.

**Ground Truth:**
> Error 401 occurs due to a missing or invalid API key in the Authorization header or if the key has been revoked.

### Case #10 — How long does data erasure under GDPR take?
- **Category**: privacy
- **Expected Sources**: `['data_privacy_gdpr.md']`
- **Retrieved Sources**: `['troubleshooting_common_errors.md', 'billing_and_subscriptions.md', 'integrations_and_webhooks.md', 'team_management_permissions.md', 'data_privacy_gdpr.md', 'onboarding_getting_started.md']`
- **Cited Sources**: `[]`
- **Groundedness**: score=1.0

**Generated Answer:**
> **Data Erasure under GDPR**  According to CloudScale's Data Privacy and GDPR Compliance policy, account owners can submit a data erasure request via **privacy@cloudscale.io**. Data deletion is completed within **30 days of identity confirmation**.

**Ground Truth:**
> Data erasure requests submitted to privacy@cloudscale.io are completed within 30 days of identity confirmation.

### Case #11 — When are inactive workspaces permanently deleted?
- **Category**: privacy
- **Expected Sources**: `['data_privacy_gdpr.md']`
- **Retrieved Sources**: `['api_integration_guide.md', 'billing_and_subscriptions.md', 'account_security.md', 'team_management_permissions.md', 'data_privacy_gdpr.md', 'onboarding_getting_started.md']`
- **Cited Sources**: `['billing_and_subscriptions.md', 'data_privacy_gdpr.md', 'team_management_permissions.md']`
- **Groundedness**: score=0.0

**Generated Answer:**
> **Workspace Inactivity and Deletion Policy**  According to the provided Context Blocks, inactive workspaces with no login activity for over 365 days are queued for automatic archival.  **Permanent Deletion Timeline**  * 30 days prior to permanent deletion: Workspace owners receive an email notification. * 7 days prior to permanent deletion: Workspace owners receive another email notification. * After 7 days: Inactive workspaces are permanently deleted.  [1] CloudScale SaaS Data Retention Policy, Section: Data Retention Policy  [2] CloudScale SaaS Team Management & Permissions, Section: Troubleshooting  [3] CloudScale SaaS Billing and Subscription Management FAQ, Section: Annual vs Monthly Subscriptions

**Ground Truth:**
> Workspaces inactive for over 365 days are queued for archival, with warning emails sent at 30 days and 7 days prior to permanent deletion.

### Case #12 — How do I create my first workspace in CloudScale?
- **Category**: onboarding
- **Expected Sources**: `['onboarding_getting_started.md']`
- **Retrieved Sources**: `['api_integration_guide.md', 'account_security.md', 'integrations_and_webhooks.md', 'team_management_permissions.md', 'onboarding_getting_started.md', 'data_privacy_gdpr.md']`
- **Cited Sources**: `['onboarding_getting_started.md', 'data_privacy_gdpr.md', 'team_management_permissions.md']`
- **Groundedness**: score=0.0

**Generated Answer:**
> **Creating Your First Workspace in CloudScale**  To create your first workspace in CloudScale, follow these steps:  ### Step 1: Create Your Account  1. Visit [app.cloudscale.io](https://app.cloudscale.io) and click **Sign Up**. 2. Provide your work email address and create a strong password (minimum 12 characters, at least one uppercase, one digit, one symbol) [1]. 3. Verify your email via the confirmation link sent within 5 minutes of registration [1]. 4. Complete your profile: add your full name, company name, and timezone [1].  ### Step 2: Create Your First Workspace  1. After logging in, click **+ New Workspace** [2]. 2. Enter a workspace name (3–50 characters, alphanumeric and hyphens only) [2]. 3. Choose your subscription plan: Starter, Pro, or Enterprise [2]. 4. Invite team members by entering their email addresses [2].  **Troubleshooting**  * If you encounter issues with workspace creation, check your spam folder and whitelist `noreply@cloudscale.io` [5]. * Ensure you are on the latest CLI version (`cloudscale --version`) and your network allows outbound HTTPS on port 443 [5].  By following these steps, you will create your first workspace in CloudScale and be ready to start collaborating, automating workflows, and scaling infrastructure.  References: [1] Onboarding Guide — Getting Started with CloudScale (onboarding_getting_started.md) [2] Team Management & Permissions (team_management_permissions.md) [5] Data Privacy and GDPR Compliance (data_privacy_gdpr.md)

**Ground Truth:**
> After login, click '+ New Workspace', enter a workspace name, choose a subscription plan, and invite team members by entering their email addresses.

### Case #13 — How do I install the CloudScale CLI on macOS?
- **Category**: onboarding
- **Expected Sources**: `['onboarding_getting_started.md']`
- **Retrieved Sources**: `['api_integration_guide.md', 'billing_and_subscriptions.md', 'integrations_and_webhooks.md', 'account_security.md', 'team_management_permissions.md', 'onboarding_getting_started.md']`
- **Cited Sources**: `[]`
- **Groundedness**: score=1.0

**Generated Answer:**
> ### Installing the CloudScale CLI on macOS  To install the CloudScale CLI on macOS, follow these steps:  1. **Open a terminal**: Open the Terminal application on your macOS machine. 2. **Run the installation command**: Run the following command to download and install the CloudScale CLI:    ```bash curl -sSL https://get.cloudscale.io/cli | bash ``` 3. **Authenticate with the CLI**: After installation, authenticate with the CLI using the following command:    ```bash cloudscale auth login ```    You will be prompted to enter your email address and password.  ### Verification  After installing and authenticating with the CLI, verify that it is working correctly by running the following command:    ```bash cloudscale --version ```    This command should display the version of the CloudScale CLI installed on your system.  ### Troubleshooting  If you encounter any issues during the installation or authentication process, refer to the [Troubleshooting First-Time Setup](#Troubleshooting First-Time Setup) section in the Onboarding Guide for assistance.

**Ground Truth:**
> Run: curl -sSL https://get.cloudscale.io/cli | bash, then authenticate with: cloudscale auth login

### Case #14 — What is the difference between Admin and Member roles?
- **Category**: team_management
- **Expected Sources**: `['team_management_permissions.md']`
- **Retrieved Sources**: `['troubleshooting_common_errors.md', 'integrations_and_webhooks.md', 'account_security.md', 'team_management_permissions.md', 'onboarding_getting_started.md', 'data_privacy_gdpr.md']`
- **Cited Sources**: `['troubleshooting_common_errors.md', 'integrations_and_webhooks.md', 'account_security.md', 'team_management_permissions.md', 'onboarding_getting_started.md', 'data_privacy_gdpr.md']`
- **Groundedness**: score=0.0

**Generated Answer:**
> **Role Differences: Admin and Member**  The main differences between the **Admin** and **Member** roles in CloudScale are:  *   **Access Level**: Admins have full control over the workspace, including billing, member management, and workspace deletion. Members, on the other hand, have standard access to create and manage resources within the workspace. *   **Permissions**: Admins can perform all actions, including creating and managing integrations, settings, and members. Members can only create and manage resources within the workspace, but not access or modify settings or other members. *   **Responsibilities**: Admins are responsible for managing the workspace, including setting up and configuring integrations, managing members, and ensuring the workspace is running smoothly. Members are responsible for using the resources and features provided by the workspace.  **[1]** CloudScale uses a role-based access control (RBAC) system with four roles: Owner, Admin, Member, and Viewer. Each role has specific permissions and responsibilities.  **[2]** The Admin role is designed for team leaders or administrators who need to manage the workspace and its resources. The Member role is suitable for team members who need to use the workspace's features and resources.  **[3]** Understanding the differences between Admin and Member roles is essential for effective team collaboration and workspace management.  **[4]** CloudScale provides a flexible and scalable solution for teams, with customizable roles and permissions to suit different needs and workflows.  **[5]** By choosing the right role, teams can ensure that resources are used efficiently and effectively, and that workspace management is streamlined and secure.  **[6]** For more information on CloudScale roles and permissions, please refer to the [Team Management & Permissions](team_management_permissions.md) documentation.

**Ground Truth:**
> Admins can manage members, integrations, and settings but cannot delete the workspace or change billing. Members have standard access to create and manage resources but cannot manage other members.

### Case #15 — How many Owners can a workspace have?
- **Category**: team_management
- **Expected Sources**: `['team_management_permissions.md']`
- **Retrieved Sources**: `['api_integration_guide.md', 'troubleshooting_common_errors.md', 'billing_and_subscriptions.md', 'team_management_permissions.md', 'data_privacy_gdpr.md', 'onboarding_getting_started.md']`
- **Cited Sources**: `['team_management_permissions.md']`
- **Groundedness**: score=0.0

**Generated Answer:**
> **Workspace Owner Limitation**  According to the provided Context Block [1], a workspace can have a maximum of **2 Owners**.  **Reference:** `# Team Management & Permissions` `## User Roles and Permissions` `| Role | Description |` `|------|-------------|` `| **Owner** | Full control: billing, member management, workspace deletion. Maximum 2 per workspace. |`  Please note that this limitation applies to the number of Owners per workspace, not per user.

**Ground Truth:**
> A workspace can have a maximum of 2 Owners.

### Case #16 — How do I connect a GitHub integration?
- **Category**: integrations
- **Expected Sources**: `['integrations_and_webhooks.md']`
- **Retrieved Sources**: `['api_integration_guide.md', 'troubleshooting_common_errors.md', 'integrations_and_webhooks.md', 'account_security.md', 'team_management_permissions.md', 'onboarding_getting_started.md']`
- **Cited Sources**: `[]`
- **Groundedness**: score=0.0

**Generated Answer:**
> **Connecting a GitHub Integration**  To connect a GitHub integration, follow these steps:  1. Go to **Settings > Integrations**. 2. Click **Connect** next to **GitHub**. 3. You will be redirected to the OAuth authorization page. 4. Grant the requested permissions and return to CloudScale. 5. The integration status changes to **Connected** within 30 seconds.  **Additional Tips:**  * Make sure you have a GitHub account and are logged in to the correct workspace. * If you encounter any issues during the authorization process, try clearing your browser cache and attempting the connection again. * If you have already connected your GitHub account and are experiencing issues, refer to the [GitHub OAuth Error Guide](https://help.cloudscale.io/troubleshooting_common_errors#error-401-unauthorized) for troubleshooting steps.  **Important:** Integration API calls from CloudScale to external services count toward those services' rate limits, not CloudScale's. If your external service rate-limits CloudScale, integration events may be delayed — not lost.

**Ground Truth:**
> Go to Settings > Integrations, click Connect next to GitHub, authorize via OAuth, and the integration status changes to Connected within 30 seconds.

### Case #17 — What happens if a webhook delivery fails?
- **Category**: integrations
- **Expected Sources**: `['integrations_and_webhooks.md']`
- **Retrieved Sources**: `['api_integration_guide.md', 'troubleshooting_common_errors.md', 'billing_and_subscriptions.md', 'account_security.md', 'integrations_and_webhooks.md', 'team_management_permissions.md']`
- **Cited Sources**: `['api_integration_guide.md', 'troubleshooting_common_errors.md', 'billing_and_subscriptions.md', 'account_security.md', 'integrations_and_webhooks.md', 'team_management_permissions.md']`
- **Groundedness**: score=0.83

**Generated Answer:**
> **Webhook Delivery Failures**  If a webhook delivery fails, CloudScale will retry the delivery up to 5 times with exponential backoff [1]. If the retry attempts fail, the webhook is marked as failed and you receive an email alert [2].  **Resolution**  To resolve webhook delivery failures, ensure that your server returns `HTTP 200 OK` asynchronously before performing heavy long-running tasks [3]. Also, verify that your server is not timing out (>5000ms response time) or responding with an HTTP status code outside the 200-299 range [4].  **Additional Considerations**  *   Webhook deliveries are retried up to 5 times with exponential backoff if your endpoint returns a non-2xx status code [5]. *   If your external service rate-limits CloudScale, integration events may be delayed — not lost [6]. *   Always store webhook secret keys securely and verify the `X-CloudScale-Signature` header on incoming payloads to ensure authenticity [7].  **References**  [1] CloudScale Webhooks Integration, "Webhook Delivery Failures"  [2] CloudScale Webhooks Integration, "Webhook Delivery Failures"  [3] CloudScale API Integration Guide, "Webhooks Integration"  [4] CloudScale Webhooks Integration, "Webhook Delivery Failures"  [5] CloudScale Webhooks Integration, "Webhook Delivery Failures"  [6] CloudScale Integrations & Webhooks, "Rate Limits for Integrations"  [7] CloudScale API Integration Guide, "Webhooks Integration"

**Ground Truth:**
> CloudScale retries failed webhook deliveries with exponential backoff: 5s, 30s, 2m, 10m, 1h. After 5 failed attempts, the webhook is marked failed and you receive an email alert.

### Case #18 — How long are audit logs retained on the Pro plan?
- **Category**: team_management
- **Expected Sources**: `['team_management_permissions.md']`
- **Retrieved Sources**: `['troubleshooting_common_errors.md', 'billing_and_subscriptions.md', 'account_security.md', 'team_management_permissions.md', 'data_privacy_gdpr.md', 'onboarding_getting_started.md']`
- **Cited Sources**: `['data_privacy_gdpr.md']`
- **Groundedness**: score=0.0

**Generated Answer:**
> **Audit Log Retention on Pro Plan**  According to the provided Context Block [3], audit logs are retained for 90 days on the Pro plan.  **Details:**  *   All member changes (invites, role changes, removals) are logged in **Settings > Audit Logs**. *   Logs are retained for 90 days on Pro and indefinitely on Enterprise.  **Note:** This information is specific to the Pro plan and may not apply to other plans or configurations.

**Ground Truth:**
> Audit logs are retained for 90 days on the Pro plan.

### Case #19 — What is the maximum file upload size for documents?
- **Category**: out_of_scope
- **Expected Sources**: `[]`
- **Retrieved Sources**: `['troubleshooting_common_errors.md', 'billing_and_subscriptions.md', 'account_security.md', 'team_management_permissions.md', 'data_privacy_gdpr.md', 'onboarding_getting_started.md']`
- **Cited Sources**: `[]`
- **Groundedness**: score=0.0

**Generated Answer:**
> **Maximum File Upload Size for Documents**  Unfortunately, I couldn't find enough information in the available documentation to answer that confidently.  However, I can suggest some possible sources where you might find the answer:  * CloudScale's documentation on file upload limits * CloudScale's support resources, such as the knowledge base or contact support * CloudScale's product roadmap or release notes  If you have any further questions or need help with something else, feel free to ask!

**Ground Truth:**
> I couldn't find enough information in the available documentation to answer that confidently.

### Case #20 — What is the capital of France?
- **Category**: out_of_scope
- **Expected Sources**: `[]`
- **Retrieved Sources**: `['api_integration_guide.md', 'billing_and_subscriptions.md', 'account_security.md', 'team_management_permissions.md', 'data_privacy_gdpr.md', 'onboarding_getting_started.md']`
- **Cited Sources**: `[]`
- **Groundedness**: score=1.0

**Generated Answer:**
> I couldn't find enough information in the available documentation to answer that confidently.

**Ground Truth:**
> I couldn't find enough information in the available documentation to answer that confidently.

### Case #21 — Can I deploy CloudScale on an on-premise Kubernetes cluster?
- **Category**: out_of_scope
- **Expected Sources**: `[]`
- **Retrieved Sources**: `['api_integration_guide.md', 'billing_and_subscriptions.md', 'integrations_and_webhooks.md', 'team_management_permissions.md', 'onboarding_getting_started.md', 'data_privacy_gdpr.md']`
- **Cited Sources**: `[]`
- **Groundedness**: score=1.0

**Generated Answer:**
> I couldn't find enough information in the available documentation to answer that confidently.

**Ground Truth:**
> I couldn't find enough information in the available documentation to answer that confidently.

### Case #22 — How do I transfer workspace ownership?
- **Category**: team_management
- **Expected Sources**: `['team_management_permissions.md']`
- **Retrieved Sources**: `['billing_and_subscriptions.md', 'account_security.md', 'integrations_and_webhooks.md', 'team_management_permissions.md', 'onboarding_getting_started.md', 'data_privacy_gdpr.md']`
- **Cited Sources**: `['billing_and_subscriptions.md', 'account_security.md', 'integrations_and_webhooks.md', 'team_management_permissions.md', 'onboarding_getting_started.md', 'data_privacy_gdpr.md']`
- **Groundedness**: score=1.0

**Generated Answer:**
> **Transferring Workspace Ownership**  To transfer workspace ownership, follow these steps:  1. **Ensure both the current Owner and the new Owner have 2FA enabled** [1]. 2. **Navigate to **Settings > Workspace > Transfer Ownership**** [2]. 3. **Enter the new Owner's email address** [3]. 4. **Confirm with your password** [4]. 5. **The new Owner receives a confirmation email and must accept within 24 hours** [5].  **Important Notes:**  * Only Owners can transfer ownership [6]. * Workspace ownership transfer is irreversible [7]. * The new Owner will have full control over the workspace, including billing, member management, and workspace deletion [8].  **References:**  [1] CloudScale Team Management & Permissions (team_management_permissions.md) - Section: Troubleshooting - Transfer Ownership  [2] CloudScale Onboarding Guide — Getting Started with CloudScale (onboarding_getting_started.md) - Section: Support - Workspace Management  [3] CloudScale Team Management & Permissions (team_management_permissions.md) - Section: Troubleshooting - Transfer Ownership  [4] CloudScale Team Management & Permissions (team_management_permissions.md) - Section: Troubleshooting - Transfer Ownership  [5] CloudScale Team Management & Permissions (team_management_permissions.md) - Section: Troubleshooting - Transfer Ownership  [6] CloudScale Team Management & Permissions (team_management_permissions.md) - Section: Troubleshooting - Transfer Ownership  [7] CloudScale Team Management & Permissions (team_management_permissions.md) - Section: Troubleshooting - Transfer Ownership  [8] CloudScale Team Management & Permissions (team_management_permissions.md) - Section: Troubleshooting - Transfer Ownership

**Ground Truth:**
> Both the current and new Owner must have 2FA enabled. Go to Settings > Workspace > Transfer Ownership, enter the new Owner's email, confirm with your password. The new Owner must accept via email within 24 hours.
