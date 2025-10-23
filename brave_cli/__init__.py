#!/usr/bin/env python3
"""Brave Search CLI - Simple command-line interface for Brave Search API"""

import os
import sys
from pathlib import Path
from typing import Optional

import requests
import typer
from rich import print as rprint
from rich.console import Console
from rich.table import Table

app = typer.Typer(help="Brave Search CLI")
console = Console()


def get_api_key() -> str:
    """Get Brave API key from environment or pa file"""
    # Try environment variable first
    api_key = os.getenv("BRAVE_API_KEY")
    if api_key:
        return api_key
    
    # Try pa file
    pa_file = Path.home() / "pa" / "brave"
    if pa_file.exists():
        return pa_file.read_text().strip()
    
    console.print("[red]Error: BRAVE_API_KEY not found[/red]")
    console.print("Set BRAVE_API_KEY environment variable or create ~/pa/brave file")
    console.print("Get an API key from: https://brave.com/search/api/")
    sys.exit(1)


@app.command()
def search(
    query: str = typer.Argument(..., help="Search query"),
    count: int = typer.Option(10, "--count", "-n", help="Number of results"),
    country: str = typer.Option("us", "--country", "-c", help="Country code"),
    safesearch: str = typer.Option("moderate", "--safesearch", "-s", help="off, moderate, or strict"),
    freshness: Optional[str] = typer.Option(None, "--freshness", "-f", help="pd (day), pw (week), pm (month), py (year)"),
    json: bool = typer.Option(False, "--json", "-j", help="Output raw JSON"),
):
    """Search the web using Brave Search API"""
    api_key = get_api_key()
    
    headers = {
        "Accept": "application/json",
        "X-Subscription-Token": api_key
    }
    
    params = {
        "q": query,
        "count": count,
        "country": country,
        "safesearch": safesearch,
    }
    
    if freshness:
        params["freshness"] = freshness
    
    try:
        response = requests.get(
            "https://api.search.brave.com/res/v1/web/search",
            headers=headers,
            params=params,
            timeout=10
        )
        
        if response.status_code == 401:
            console.print("[red]Error: Invalid API key[/red]")
            sys.exit(1)
        elif response.status_code == 429:
            console.print("[red]Error: Rate limit exceeded[/red]")
            sys.exit(1)
        elif response.status_code != 200:
            console.print(f"[red]Error: API returned status {response.status_code}[/red]")
            console.print(response.text)
            sys.exit(1)
        
        data = response.json()
        
        if json:
            import json as jsonlib
            print(jsonlib.dumps(data, indent=2))
            return
        
        # Display results
        web_results = data.get("web", {}).get("results", [])
        
        if not web_results:
            console.print("[yellow]No results found[/yellow]")
            return
        
        console.print(f"\n[bold]Found {len(web_results)} results:[/bold]\n")
        
        for i, result in enumerate(web_results, 1):
            title = result.get("title", "No title")
            url = result.get("url", "")
            description = result.get("description", "")
            
            console.print(f"[bold cyan]{i}. {title}[/bold cyan]")
            console.print(f"[blue]{url}[/blue]")
            if description:
                # Truncate long descriptions
                if len(description) > 200:
                    description = description[:197] + "..."
                console.print(f"{description}")
            console.print()
        
    except requests.exceptions.RequestException as e:
        console.print(f"[red]Error: Network request failed - {e}[/red]")
        sys.exit(1)


@app.command()
def news(
    query: str = typer.Argument(..., help="News search query"),
    count: int = typer.Option(10, "--count", "-n", help="Number of results"),
    country: str = typer.Option("us", "--country", "-c", help="Country code"),
    json: bool = typer.Option(False, "--json", "-j", help="Output raw JSON"),
):
    """Search news using Brave Search API"""
    api_key = get_api_key()
    
    headers = {
        "Accept": "application/json",
        "X-Subscription-Token": api_key
    }
    
    params = {
        "q": query,
        "count": count,
        "country": country,
    }
    
    try:
        response = requests.get(
            "https://api.search.brave.com/res/v1/news/search",
            headers=headers,
            params=params,
            timeout=10
        )
        
        if response.status_code != 200:
            console.print(f"[red]Error: API returned status {response.status_code}[/red]")
            sys.exit(1)
        
        data = response.json()
        
        if json:
            import json as jsonlib
            print(jsonlib.dumps(data, indent=2))
            return
        
        results = data.get("results", [])
        
        if not results:
            console.print("[yellow]No results found[/yellow]")
            return
        
        console.print(f"\n[bold]Found {len(results)} news results:[/bold]\n")
        
        for i, result in enumerate(results, 1):
            title = result.get("title", "No title")
            url = result.get("url", "")
            description = result.get("description", "")
            age = result.get("age", "")
            
            console.print(f"[bold cyan]{i}. {title}[/bold cyan]")
            console.print(f"[blue]{url}[/blue]")
            if age:
                console.print(f"[dim]{age}[/dim]")
            if description:
                if len(description) > 200:
                    description = description[:197] + "..."
                console.print(f"{description}")
            console.print()
        
    except requests.exceptions.RequestException as e:
        console.print(f"[red]Error: Network request failed - {e}[/red]")
        sys.exit(1)


if __name__ == "__main__":
    app()
