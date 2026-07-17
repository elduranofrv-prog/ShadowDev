# 💬 ShadowChat — Real-Time Public Chat

A real-time public chat application built with **React + Vite** and **Firebase** (Spark free plan).  
No custom backend server required — everything runs on Firebase services.

![ShadowChat](https://img.shields.io/badge/React-18-61dafb?style=flat&logo=react) ![Firebase](https://img.shields.io/badge/Firebase-10-ffca28?style=flat&logo=firebase) ![Vite](https://img.shields.io/badge/Vite-5-646cff?style=flat&logo=vite)

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🔐 **Google Sign-In** | Authenticate via Firebase Auth with Google OAuth |
| 💬 **Real-Time Chat** | All users see messages instantly via Firebase Realtime Database |
| 🟢 **User Presence** | Shows online/offline status using `onDisconnect()` |
| 🕐 **Local Timestamps** | Messages show time in Africa/Nairobi timezone (configurable) |
| 🚫 **Profanity Filter** | Client-side filter blocks inappropriate language before posting |
| 📜 **Message History** | Last 100 messages loaded via Firebase query limit |
| 📱 **Mobile-First UI** | Responsive design with plain CSS — works great on all devices |

---

## 🏗️ Project Structure

```
ShadowDev/
├── public/
├── src/
│   ├── components/
│   │   ├── ChatRoom.jsx          # Main chat layout
│   │   ├── Header.jsx            # Top bar with user info & sign-out
│   │   ├── Login.jsx             # Google Sign-In screen
│   │   ├── Message.jsx           # Individual message bubble
│   │   ├── MessageInput.jsx      # Text input with validation
│   │   ├── MessageList.jsx       # Scrollable message feed
│   │   └── PresenceIndicator.jsx # Online users panel
│   ├── context/
│   │   └── AuthContext.jsx       # Firebase auth state provider
│   ├── styles/
│   │   ├── App.css
│   │   ├── ChatRoom.css
│   │   ├── Header.css
│   │   ├── index.css             # Global reset & CSS variables
│   │   ├── Login.css
│   │   ├── Message.css
│   │   ├── MessageInput.css
│   │   ├── MessageList.css
│   │   └── Presence.css
│   ├── utils/
│   │   ├── authHelpers.js        # Sign-in / sign-out functions
│   │   ├── profanityFilter.js    # Client-side word filter
│   │   └── timeUtils.js          # Timezone-aware formatting
│   ├── App.jsx                   # Root component
│   ├── firebase.js               # Firebase initialization
│   └── main.jsx                  # React entry point
├── .env.example                  # Environment variable template
├── firebase.database.rules.json  # Recommended Realtime DB rules
├── index.html
├── package.json
├── vite.config.js
└── README.md
```

---

## 🚀 Firebase Project Setup Guide

### Step 1: Create a Firebase Project

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Click **"Add project"**
3. Name your project (e.g., `shadowchat`)
4. You can disable Google Analytics (not needed for free tier)
5. Click **Create project**

### Step 2: Enable Google Authentication

1. In Firebase Console, go to **Build → Authentication**
2. Click **"Get started"**
3. Go to the **Sign-in method** tab
4. Click **Google** → Enable it
5. Set a support email (your Gmail)
6. Click **Save**

### Step 3: Set Up Realtime Database

1. Go to **Build → Realtime Database**
2. Click **"Create Database"**
3. Choose a location (pick the closest region to your users)
4. Select **Start in test mode** (we'll add proper rules below)
5. Click **Enable**

### Step 4: Configure Database Security Rules

1. In Realtime Database, go to the **Rules** tab
2. Replace the default rules with the contents of `firebase.database.rules.json` from this project:

```json
{
  "rules": {
    "messages": {
      ".read": "auth != null",
      ".write": "auth != null",
      ".indexOn": ["timestamp"],
      ".validate": "newData.hasChildren(['text', 'displayName', 'uid', 'timestamp'])",
      "$messageId": {
        "text": {
          ".validate": "newData.isString() && newData.val().length > 0 && newData.val().length <= 500"
        }
      }
    },
    "presence": {
      ".read": "auth != null",
      "$uid": {
        ".write": "auth != null && auth.uid === $uid",
        ".validate": "newData.hasChildren(['displayName', 'online'])"
      }
    }
  }
}
```

3. Click **Publish**

### Step 5: Register Your Web App

1. In Firebase Console, go to **Project Settings** (⚙️ icon)
2. Scroll to **"Your apps"** section
3. Click the **Web** icon (`</>`)
4. Register your app with a nickname (e.g., `shadowchat-web`)
5. You'll see a config object like this:

```javascript
const firebaseConfig = {
  apiKey: "AIzaSy...",
  authDomain: "your-project.firebaseapp.com",
  databaseURL: "https://your-project-default-rtdb.firebaseio.com",
  projectId: "your-project-id",
  storageBucket: "your-project.appspot.com",
  messagingSenderId: "123456789",
  appId: "1:123456789:web:abcdef"
};
```

6. **Copy these values** — you need them in the next step.

### Step 6: Configure Authorized Domains

1. Go to **Authentication → Settings → Authorized domains**
2. Add `localhost`, `127.0.0.1`, and your production domain
3. Firebase automatically adds `*.firebaseapp.com` and `*.web.app`

---

## 🛠️ Local Development Setup

### Prerequisites

- **Node.js** 18+ and **npm** (or yarn/pnpm)

### Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd ShadowDev

# Install dependencies
npm install
```

### Environment Variables

1. Copy the example env file:

```bash
cp .env.example .env
```

2. Open `.env` and fill in your Firebase config values from Step 5:

```env
VITE_FIREBASE_API_KEY=AIzaSy...
VITE_FIREBASE_AUTH_DOMAIN=your-project.firebaseapp.com
VITE_FIREBASE_DATABASE_URL=https://your-project-default-rtdb.firebaseio.com
VITE_FIREBASE_PROJECT_ID=your-project-id
VITE_FIREBASE_STORAGE_BUCKET=your-project.appspot.com
VITE_FIREBASE_MESSAGING_SENDER_ID=123456789
VITE_FIREBASE_APP_ID=1:123456789:web:abcdef
```

### Run the Dev Server

```bash
npm run dev
```

Open [http://localhost:5173](http://localhost:5173) in your browser.

### Build for Production

```bash
npm run build
```

The output will be in the `dist/` folder.

---

## 🌐 Deployment (Free Options)

### Firebase Hosting (Recommended)

```bash
# Install Firebase CLI
npm install -g firebase-tools

# Login to Firebase
firebase login

# Initialize hosting in your project root
firebase init hosting
# → Select your Firebase project
# → Set public directory to: dist
# → Configure as single-page app: Yes
# → Don't overwrite index.html: No

# Build and deploy
npm run build
firebase deploy --only hosting
```

### Netlify / Vercel

Both platforms support Vite out of the box:
1. Connect your Git repository
2. Set build command: `npm run build`
3. Set output directory: `dist`
4. Add your `.env` variables in the platform dashboard

---

## 📊 Firebase Spark Plan Limits

| Service | Free Limit |
|---------|-----------|
| Realtime Database | 1 GB stored, 10 GB/month download |
| Authentication | Unlimited sign-ins |
| Hosting | 10 GB stored, 360 MB/day transfer |
| Concurrent DB connections | 100 |

> ⚠️ **Important**: The 100 concurrent connection limit means ~100 simultaneous users. For a small community chat, this is usually sufficient.

---

## 🔒 Security Notes

- **Client-side profanity filter** is a UX convenience only — it can be bypassed. Server-side validation in Firebase rules provides the real protection layer.
- **Database rules** ensure only authenticated users can read/write.
- **Presence data** is cleaned up automatically via `onDisconnect()` when a user's connection drops.
- **Never commit** your `.env` file to version control.

---

## 🎨 Customization

### Change Default Timezone

Edit `src/utils/timeUtils.js`:

```javascript
const DEFAULT_TIMEZONE = 'Africa/Nairobi'; // Change to any IANA timezone
```

### Add Words to Profanity Filter

Edit `src/utils/profanityFilter.js` and add words to the `BLOCKED_WORDS` array.

### Theme Colors

Edit CSS variables in `src/styles/index.css`:

```css
:root {
  --color-bg: #0f0f1a;        /* Background */
  --color-primary: #6c63ff;    /* Primary brand color */
  --color-accent: #00d4aa;     /* Accent color */
  --color-bubble-own: #6c63ff; /* Your message bubble */
  --color-bubble-other: #22223a; /* Others' message bubble */
}
```

---

## 📄 License

MIT — feel free to use and modify.

---

Built with ❤️ using React, Vite, and Firebase.
