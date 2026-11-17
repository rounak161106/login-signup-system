# User Guide: Login and Signup System

This guide provides end-to-end instructions for using the **Login and Signup System** desktop application.

---

## Table of Contents
1. [Starting the Application](#1-starting-the-application)
2. [Creating an Account (Signup)](#2-creating-an-account-signup)
3. [Signing In (Login)](#3-signing-in-login)
4. [Account Protection & Temporary Lockout](#4-account-protection--temporary-lockout)
5. [Navigating the Dashboard](#5-navigating-the-dashboard)
6. [Inspecting Account Activity](#6-inspecting-account-activity)
7. [Updating Your Password (Settings)](#7-updating-your-password-settings)
8. [Signing Out](#8-signing-out)

---

## 1. Starting the Application

Launch the desktop client by running the following command from the project root:

```powershell
.venv\Scripts\python.exe main.py
```

The application opens centered on screen in an 840 × 580 window, displaying the **Login** screen.

---

## 2. Creating an Account (Signup)

If you are a new user:
1. On the Login screen, click **"Create an account →"** at the bottom of the right panel.
2. The **Signup** screen will appear with an asymmetric split-screen layout:
   - **Left Panel:** Displays live password requirements and security guidance.
   - **Right Panel:** Contains the registration form fields.

### Form Instructions:
- **Username:**
  - Must be between 3 and 20 characters long.
  - Allowed characters: lowercase letters, uppercase letters, numbers, and underscores (`_`).
  - No spaces or punctuation symbols are allowed.
  - Usernames are case-insensitive (e.g., `Alice` and `alice` refer to the same account).
- **Password:**
  - Must satisfy the 5-point password policy:
    1. At least 8 characters long.
    2. At least one uppercase letter (`A-Z`).
    3. At least one lowercase letter (`a-z`).
    4. At least one numeric digit (`0-9`).
    5. At least one special symbol (e.g., `!@#$%^&*`).
  - As you type, the **Live Policy Checklist** on the left panel updates dynamically, displaying a green checkmark (`✓`) for satisfied rules and a neutral dot (`○`) for pending rules.
  - The **Strength Meter** below the password field displays real-time scoring (`Weak`, `Fair`, `Good`, `Strong`).
- **Confirm Password:**
  - Enter the exact same password.
  - Real-time confirmation feedback will appear above the entry box:
    - Blue text: *"Passwords match ✓"*
    - Red text: *"Passwords do not match"*
- **Password Visibility:** Click the **"Show"** / **"Hide"** button to toggle masking on either field independently.
- **Submit:** Click **"Create account →"** or press `Enter` on the confirmation field.
- **Success:** Upon successful registration, the application navigates back to the Login screen with a green notification banner: *"Account created successfully. Please log in."*

---

## 3. Signing In (Login)

1. On the **Login** screen, enter your registered **Username** and **Password**.
2. **Keyboard Navigation:** You can press `Enter` in the Username field to advance focus directly to the Password field, and press `Enter` in the Password field to submit the form.
3. If valid credentials are provided:
   - You are authenticated and directed immediately to your personalized **Dashboard**.
4. If invalid credentials are provided:
   - A red error banner displays: *"Invalid username or password."*
   - The password field is cleared and refocused for immediate re-entry.

---

## 4. Account Protection & Temporary Lockout

To protect accounts against automated brute-force guessing:
- Each incorrect password attempt increments a failure counter.
- On the **5th consecutive failed attempt**, the account is temporarily locked for **5 minutes (300 seconds)**.
- A red alert banner notifies you:
  ```text
  Account temporarily locked due to 5 failed attempts. Please try again in 5 minutes.
  ```
- Any subsequent login attempt during the active lockout window is rejected and displays the exact remaining time (e.g., *"Account temporarily locked. Please try again in 3m 42s."*).
- After the 5-minute lockout period expires, entering the correct password immediately unlocks the account, resets the failure counter to 0, and logs you into the Dashboard.

---

## 5. Navigating the Dashboard

Once authenticated, the **Dashboard** presents your account overview:

1. **Top Masthead:**
   - Displays application title, authenticated username badge, navigation links, and a prominent **"Sign Out"** button.
2. **Account Profile Card (Left):**
   - **Username:** Your registered account name.
   - **Member Since:** Account registration timestamp formatted in your local timezone.
   - **Previous Login:** Timestamp of your prior session (or *"No previous sign-in"* on your first login).
   - **Session Status:** Displays a green indicator dot and *"Active Local Session"*.
   - **Shortcut:** *"Manage in Settings →"* takes you directly to Account Settings.
3. **Protection & Policy Card (Right):**
   - **Account Status:** *"Active"* with a green status indicator.
   - **Failed Attempts:** Number of recorded failed login attempts currently pending.
   - **Lockout Policy:** Documents the 5-attempt threshold and 5-minute duration.
   - **Shortcut:** *"View Audit Log →"* takes you to your Activity Log.
4. **Recent Security Event Card (Bottom):**
   - Shows the most recent security action recorded for your account (e.g., *"Successful login"* or *"Password changed successfully"*).

---

## 6. Inspecting Account Activity

Click **"Activity Log →"** in the top masthead or from the dashboard card.

The **Account Activity** screen displays a chronological audit trail (latest events first):
- **Event Type:** `LOGIN_SUCCESS`, `LOGIN_FAILED`, `ACCOUNT_LOCKED`, or `PASSWORD_CHANGED`.
- **Date & Time (Local):** Exact timestamp converted to your local system time.
- **Description / Status:** Plain-language summary of what occurred.

*Note: All security events are written atomically to SQLite and persist across application restarts.*

---

## 7. Updating Your Password (Settings)

Click **"Settings →"** in the top masthead to access Account Settings.

### Steps to Change Password:
1. **Enter Current Password:** Verifies your identity against your stored hash.
2. **Enter New Password:** Must meet the 5-point password policy. The live strength meter provides real-time scoring.
3. **Confirm New Password:** Real-time feedback confirms whether the fields match.
4. **Keyboard Navigation:** Press `Enter` to fluidly advance from Current Password → New Password → Confirm Password → Submit.
5. **Submit:** Click **"Update Password →"** or press `Enter` in the confirmation box.
6. **Result:**
   - On success: A green banner confirms *"Password updated successfully."* All input fields are cleared.
   - A `PASSWORD_CHANGED` event is logged in your Activity Log.
   - Your old password is immediately invalidated. Future sign-ins require the new password.

---

## 8. Signing Out

To terminate your session:
1. Click **"Sign Out"** in the top masthead from any internal screen (Dashboard, Activity, or Settings).
2. The application wipes your in-memory session data cleanly and redirects to the **Login** screen with an informative banner: *"You have been signed out successfully."*
3. All internal screens are guarded: attempting to access them without signing in redirects back to Login.
