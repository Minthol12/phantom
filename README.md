# 👻 PHANTOM – Social Media Impersonation & Disinformation Engine

**EDUCATIONAL USE ONLY**

<span style="color:red; font-weight:bold; font-size:1.2em;">⚠️ THIS TOOL IS FOR AUTHORIZED SECURITY TRAINING AND RESEARCH ONLY.  
UNAUTHORIZED USE AGAINST REAL PERSONS OR SYSTEMS IS ILLEGAL AND UNETHICAL.  
YOU ASSUME ALL LIABILITY FOR ANY MISUSE.</span>

---

## 📖 Description

Phantom is a **real‑world offensive security tool** designed to demonstrate how adversaries create convincing fake online personas, generate AI‑powered content, and automate social media engagement. It integrates with:

- **Twitter (X) API v2** – post tweets as a persona  
- **Mastodon API** – post toots on any Mastodon instance  
- **OpenAI GPT** or **local GPT‑2** – generate realistic posts and comments  
- **thispersondoesnotexist.com** – fetch AI‑generated profile pictures  

All actions are logged locally, and every real post requires explicit confirmation to prevent accidental misuse.

---

## ✨ Features

- **Persona Management** – Create, store, and switch between multiple fake identities.
- **AI Profile Pictures** – Automatically download a unique, AI‑generated face for each persona.
- **AI Text Generation** – Choose between:
  - `mock` (simple templates, no API key)
  - `gpt2` (local GPT‑2 model – free, but large download)
  - `openai` (GPT‑3.5/4 – requires API key and payment)
- **Real Social Media Posting** – Post to Twitter or Mastodon using your own developer credentials.
- **Comment Generation** – Create context‑aware replies to existing posts.
- **Activity Logging** – All posts, account creations, and generations are saved to `~/.phantom/posts.log`.
- **Safety Confirmations** – Configurable; by default you must confirm every external action.
- **Rich CLI Menu** – Easy navigation with numbered options (BLACKGLASS style).

---

## ⚖️ Legal & Ethical Warning (Read Carefully)

<span style="color:red; font-weight:bold;">UNAUTHORIZED USE OF THIS TOOL IS A CRIME.</span>  
- **Do not** create fake accounts on real platforms without permission.
- **Do not** impersonate real individuals.
- **Do not** use this tool to spread misinformation, harass anyone, or violate any platform's Terms of Service.
- **Do not** target any person, organization, or system without explicit written consent.

This tool is intended **solely** for:
- Authorized penetration testing
- Academic research in a controlled lab environment
- Security training courses

The author assumes **no liability** for any misuse. By using this software, you agree to take full responsibility for your actions.

---

## 🛠️ Prerequisites

- **Python 3.8+**  
- **API Keys** (only if you want real social media posting or OpenAI generation):
  - [Twitter Developer Account](https://developer.twitter.com/) – create a project and obtain API keys & tokens.
  - [Mastodon Account](https://joinmastodon.org/) – generate an access token in your instance's settings.
  - [OpenAI API Key](https://platform.openai.com/) – for GPT‑3.5/4 (paid).
- **Internet connection** – for fetching profile pictures and (optionally) AI models.

---

## 📦 Installation

1. **Clone or download** this repository, then navigate into the folder:
   ```bash
   git clone https://github.com/yourname/phantom.git
   cd phantom