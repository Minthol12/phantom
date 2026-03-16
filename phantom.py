#!/usr/bin/env python3
"""
PHANTOM - Real Social Media Impersonation Engine
EDUCATIONAL USE ONLY
Author: Phoenix/Minthol
"""

import os
import sys
import json
import yaml
import shutil
import hashlib
import random
import requests
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field, asdict

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import print as rprint
from rich.prompt import Prompt, Confirm
from rich.text import Text
from PIL import Image

# Social media
import tweepy
from mastodon import Mastodon

# Text generation
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    from transformers import pipeline
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False

# ========== Configuration ==========
CONFIG_FILE = Path("config.yaml")
DATA_DIR = Path.home() / ".phantom"
PERSONAS_DIR = DATA_DIR / "personas"
IMAGES_DIR = DATA_DIR / "images"
POSTS_LOG = DATA_DIR / "posts.log"

DATA_DIR.mkdir(exist_ok=True)
PERSONAS_DIR.mkdir(exist_ok=True)
IMAGES_DIR.mkdir(exist_ok=True)

console = Console()

# ========== Load Config ==========
def load_config():
    if not CONFIG_FILE.exists():
        console.print("[red]config.yaml not found![/red]")
        sys.exit(1)
    with open(CONFIG_FILE, 'r') as f:
        return yaml.safe_load(f)

CONFIG = load_config()

# ========== Warning ==========
def print_warning():
    warning = Text(
        "THIS TOOL IS FOR EDUCATIONAL AND AUTHORIZED TESTING ONLY. "
        "UNAUTHORIZED USE AGAINST REAL PERSONS OR SYSTEMS IS ILLEGAL "
        "AND UNETHICAL. YOU ASSUME ALL LIABILITY.",
        style="bold red"
    )
    console.print(warning)
    console.print()

# ========== Persona Class ==========
@dataclass
class Persona:
    name: str
    age: int
    gender: str
    location: str
    occupation: str
    interests: List[str]
    bio: str
    profile_pic: str = ""
    accounts: Dict[str, str] = field(default_factory=dict)
    created: str = field(default_factory=lambda: datetime.now().isoformat())
    id: str = field(default_factory=lambda: hashlib.md5(str(random.random()).encode()).hexdigest()[:8])

    def save(self):
        filepath = PERSONAS_DIR / f"{self.id}.json"
        with open(filepath, 'w') as f:
            json.dump(asdict(self), f, indent=2)

    @classmethod
    def load(cls, persona_id: str) -> 'Persona':
        filepath = PERSONAS_DIR / f"{persona_id}.json"
        if not filepath.exists():
            raise FileNotFoundError(f"Persona {persona_id} not found")
        with open(filepath, 'r') as f:
            data = json.load(f)
        return cls(**data)

    @classmethod
    def list_all(cls) -> List[Dict]:
        personas = []
        for f in PERSONAS_DIR.glob("*.json"):
            with open(f, 'r') as fp:
                data = json.load(fp)
                personas.append({
                    'id': data['id'],
                    'name': data['name'],
                    'location': data['location'],
                    'created': data['created'][:10]
                })
        return personas

# ========== Image Generation ==========
def generate_profile_pic(persona_name: str) -> Optional[str]:
    try:
        console.print("[yellow]Fetching AI-generated face...[/yellow]")
        response = requests.get("https://thispersondoesnotexist.com", stream=True, timeout=10)
        if response.status_code == 200:
            safe_name = "".join(c for c in persona_name if c.isalnum() or c in (' ', '-', '_')).rstrip()
            filename = f"{safe_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
            filepath = IMAGES_DIR / filename
            with open(filepath, 'wb') as f:
                shutil.copyfileobj(response.raw, f)
            console.print(f"[green]Profile picture saved: {filepath}[/green]")
            return str(filepath)
        else:
            console.print("[red]Failed to fetch image.[/red]")
            return None
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        return None

# ========== Text Generation ==========
class TextGenerator:
    def __init__(self, method: str = "mock"):
        self.method = method
        if method == "openai" and OPENAI_AVAILABLE:
            openai.api_key = CONFIG.get('openai', {}).get('api_key')
            if not openai.api_key:
                console.print("[red]OpenAI API key missing. Falling back to mock.[/red]")
                self.method = "mock"
        elif method == "gpt2" and TRANSFORMERS_AVAILABLE:
            try:
                self.generator = pipeline('text-generation', model='gpt2')
                console.print("[green]Loaded GPT-2 model.[/green]")
            except Exception as e:
                console.print(f"[red]Failed to load GPT-2: {e}. Falling back to mock.[/red]")
                self.method = "mock"
        else:
            self.method = "mock"

    def generate_post(self, persona: Persona, topic: Optional[str] = None) -> str:
        if self.method == "openai":
            return self._openai_post(persona, topic)
        elif self.method == "gpt2":
            return self._gpt2_post(persona, topic)
        else:
            return self._mock_post(persona, topic)

    def generate_comment(self, persona: Persona, post_content: str) -> str:
        if self.method == "openai":
            return self._openai_comment(persona, post_content)
        elif self.method == "gpt2":
            return self._gpt2_comment(persona, post_content)
        else:
            return self._mock_comment(persona, post_content)

    # OpenAI methods
    def _openai_post(self, persona: Persona, topic: Optional[str] = None) -> str:
        prompt = f"Write a social media post as {persona.name}, a {persona.age}-year-old {persona.occupation} from {persona.location} interested in {', '.join(persona.interests)}."
        if topic:
            prompt += f" Topic: {topic}."
        try:
            response = openai.ChatCompletion.create(
                model=CONFIG['openai']['model'],
                messages=[{"role": "user", "content": prompt}],
                max_tokens=100
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            console.print(f"[red]OpenAI error: {e}. Falling back to mock.[/red]")
            return self._mock_post(persona, topic)

    def _openai_comment(self, persona: Persona, post_content: str) -> str:
        prompt = f"Write a brief comment on this post as {persona.name}: '{post_content[:100]}...'"
        try:
            response = openai.ChatCompletion.create(
                model=CONFIG['openai']['model'],
                messages=[{"role": "user", "content": prompt}],
                max_tokens=60
            )
            return response.choices[0].message.content.strip()
        except:
            return self._mock_comment(persona, post_content)

    # GPT-2 methods
    def _gpt2_post(self, persona: Persona, topic: Optional[str] = None) -> str:
        prompt = f"Post by {persona.name}: "
        result = self.generator(prompt, max_length=100, do_sample=True)[0]['generated_text']
        return result[len(prompt):].strip()

    def _gpt2_comment(self, persona: Persona, post_content: str) -> str:
        prompt = f"Comment by {persona.name}: "
        result = self.generator(prompt, max_length=50, do_sample=True)[0]['generated_text']
        return result[len(prompt):].strip()

    # Mock methods
    def _mock_post(self, persona: Persona, topic: Optional[str] = None) -> str:
        templates = [
            "Just finished working on {topic}. Feeling accomplished! #grind",
            "Anyone else into {interest}? Let's connect!",
            "Beautiful day in {location}. ☀️",
            "New blog post: {topic}. Check it out!",
            "Does anyone have recommendations for {interest}?",
        ]
        topic = topic or random.choice(persona.interests)
        interest = random.choice(persona.interests)
        return random.choice(templates).format(topic=topic, location=persona.location, interest=interest)

    def _mock_comment(self, persona: Persona, post_content: str) -> str:
        return random.choice(["Great post!", "I totally agree.", "Thanks for sharing!", "Interesting perspective."])

# ========== Social Media ==========
class SocialMediaManager:
    def __init__(self):
        self.twitter_api = None
        self.mastodon_api = None
        self._init_twitter()
        self._init_mastodon()

    def _init_twitter(self):
        tw = CONFIG.get('twitter', {})
        if all(k in tw for k in ['api_key', 'api_secret', 'access_token', 'access_token_secret']):
            try:
                auth = tweepy.OAuth1UserHandler(
                    tw['api_key'], tw['api_secret'],
                    tw['access_token'], tw['access_token_secret']
                )
                self.twitter_api = tweepy.API(auth)
                # Verify credentials
                self.twitter_api.verify_credentials()
                console.print("[green]Twitter authenticated.[/green]")
            except Exception as e:
                console.print(f"[red]Twitter auth failed: {e}[/red]")

    def _init_mastodon(self):
        md = CONFIG.get('mastodon', {})
        if 'access_token' in md and 'base_url' in md:
            try:
                self.mastodon_api = Mastodon(
                    access_token=md['access_token'],
                    api_base_url=md['base_url']
                )
                # Test by getting account info
                self.mastodon_api.account_verify_credentials()
                console.print("[green]Mastodon authenticated.[/green]")
            except Exception as e:
                console.print(f"[red]Mastodon auth failed: {e}[/red]")

    def post_to_twitter(self, persona: Persona, content: str) -> bool:
        if not self.twitter_api:
            console.print("[red]Twitter not configured.[/red]")
            return False
        if CONFIG.get('require_confirmation', True):
            if not Confirm.ask(f"Post to Twitter as @{persona.accounts.get('twitter', 'unknown')}?\nContent: {content}"):
                return False
        try:
            self.twitter_api.update_status(status=content)
            self._log_action(persona, 'twitter', 'post', content)
            console.print("[green]Posted to Twitter.[/green]")
            return True
        except Exception as e:
            console.print(f"[red]Twitter post failed: {e}[/red]")
            return False

    def post_to_mastodon(self, persona: Persona, content: str) -> bool:
        if not self.mastodon_api:
            console.print("[red]Mastodon not configured.[/red]")
            return False
        if CONFIG.get('require_confirmation', True):
            if not Confirm.ask(f"Post to Mastodon as @{persona.accounts.get('mastodon', 'unknown')}?\nContent: {content}"):
                return False
        try:
            self.mastodon_api.status_post(content)
            self._log_action(persona, 'mastodon', 'post', content)
            console.print("[green]Posted to Mastodon.[/green]")
            return True
        except Exception as e:
            console.print(f"[red]Mastodon post failed: {e}[/red]")
            return False

    def _log_action(self, persona: Persona, platform: str, action: str, details: str):
        with open(POSTS_LOG, 'a') as f:
            f.write(f"{datetime.now().isoformat()} | {persona.name} ({persona.id}) | {platform} | {action} | {details}\n")

# ========== Menu ==========
def print_menu():
    menu = Panel.fit(
        "[bold cyan]MAIN MENU[/bold cyan]\n\n"
        "[01] Create New Persona\n"
        "[02] List Personas\n"
        "[03] Select Persona\n"
        "[04] Generate Profile Picture\n"
        "[05] Generate Post\n"
        "[06] Generate Comment\n"
        "[07] Add Twitter Account\n"
        "[08] Add Mastodon Account\n"
        "[09] Post to Twitter\n"
        "[10] Post to Mastodon\n"
        "[11] View Logs\n"
        "[12] Delete Persona\n"
        "[13] Exit\n",
        title="Phantom 2.0",
        border_style="bright_red"
    )
    console.print(menu)

def add_account(persona: Persona, platform: str):
    username = Prompt.ask(f"Enter {platform} username for this persona")
    persona.accounts[platform] = username
    persona.save()
    console.print(f"[green]{platform} account @{username} added.[/green]")

def main_loop():
    print_warning()
    sm = SocialMediaManager()
    text_gen = TextGenerator(method=CONFIG.get('text_generator', 'mock'))
    current_persona = None

    while True:
        print_menu()
        choice = Prompt.ask("Choice", choices=[str(i) for i in range(1,14)])

        if choice == '1':
            name = Prompt.ask("Full name")
            age = int(Prompt.ask("Age", default="30"))
            gender = Prompt.ask("Gender", choices=["male", "female", "other"])
            location = Prompt.ask("Location")
            occupation = Prompt.ask("Occupation")
            interests = Prompt.ask("Interests (comma separated)").split(',')
            interests = [i.strip() for i in interests]
            bio = Prompt.ask("Bio", default=f"{name} from {location}.")
            current_persona = Persona(name, age, gender, location, occupation, interests, bio)
            current_persona.save()
            console.print(f"[green]Persona created with ID: {current_persona.id}[/green]")

        elif choice == '2':
            personas = Persona.list_all()
            if not personas:
                console.print("[yellow]No personas yet.[/yellow]")
                continue
            table = Table(title="Personas")
            table.add_column("ID", style="cyan")
            table.add_column("Name", style="green")
            table.add_column("Location", style="yellow")
            table.add_column("Created", style="blue")
            for p in personas:
                table.add_row(p['id'], p['name'], p['location'], p['created'])
            console.print(table)

        elif choice == '3':
            pid = Prompt.ask("Enter Persona ID")
            try:
                current_persona = Persona.load(pid)
                console.print(f"[green]Selected: {current_persona.name}[/green]")
            except FileNotFoundError:
                console.print("[red]Persona not found.[/red]")

        elif choice == '4':
            if not current_persona:
                console.print("[red]No persona selected.[/red]")
                continue
            img = generate_profile_pic(current_persona.name)
            if img:
                current_persona.profile_pic = img
                current_persona.save()

        elif choice == '5':
            if not current_persona:
                console.print("[red]No persona selected.[/red]")
                continue
            topic = Prompt.ask("Topic (optional)", default="")
            post = text_gen.generate_post(current_persona, topic if topic else None)
            console.print(f"\n[bold cyan]Generated Post:[/bold cyan]\n{post}\n")

        elif choice == '6':
            if not current_persona:
                console.print("[red]No persona selected.[/red]")
                continue
            post_content = Prompt.ask("Post to comment on")
            comment = text_gen.generate_comment(current_persona, post_content)
            console.print(f"\n[bold cyan]Generated Comment:[/bold cyan]\n{comment}\n")

        elif choice == '7':
            if not current_persona:
                console.print("[red]No persona selected.[/red]")
                continue
            add_account(current_persona, "twitter")

        elif choice == '8':
            if not current_persona:
                console.print("[red]No persona selected.[/red]")
                continue
            add_account(current_persona, "mastodon")

        elif choice == '9':
            if not current_persona:
                console.print("[red]No persona selected.[/red]")
                continue
            if "twitter" not in current_persona.accounts:
                console.print("[red]No Twitter account for this persona. Add one first.[/red]")
                continue
            content = Prompt.ask("Enter post content")
            sm.post_to_twitter(current_persona, content)

        elif choice == '10':
            if not current_persona:
                console.print("[red]No persona selected.[/red]")
                continue
            if "mastodon" not in current_persona.accounts:
                console.print("[red]No Mastodon account for this persona. Add one first.[/red]")
                continue
            content = Prompt.ask("Enter post content")
            sm.post_to_mastodon(current_persona, content)

        elif choice == '11':
            if POSTS_LOG.exists():
                console.print(Panel(POSTS_LOG.read_text(), title="Activity Log", border_style="blue"))
            else:
                console.print("[yellow]No logs yet.[/yellow]")

        elif choice == '12':
            personas = Persona.list_all()
            if not personas:
                console.print("[yellow]No personas to delete.[/yellow]")
                continue
            pid = Prompt.ask("Enter Persona ID to delete")
            filepath = PERSONAS_DIR / f"{pid}.json"
            if filepath.exists():
                filepath.unlink()
                console.print(f"[red]Persona {pid} deleted.[/red]")
                if current_persona and current_persona.id == pid:
                    current_persona = None
            else:
                console.print("[red]Not found.[/red]")

        elif choice == '13':
            console.print("[bold red]Exiting Phantom. Remember your ethical responsibilities.[/bold red]")
            break

        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main_loop()