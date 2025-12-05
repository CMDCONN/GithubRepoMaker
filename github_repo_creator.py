#!/usr/bin/env python3
"""
GitHub Repository Creator
A modern GUI application to create GitHub repositories using curl commands.
"""

import flet as ft
import subprocess
import json
import threading


def main(page: ft.Page):
    """Main application function"""
    # Page settings
    page.title = "GitHub Repository Creator"
    page.window.width = 700
    page.window.height = 700
    page.window.resizable = False
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 20
    page.bgcolor = "#f5f5f5"
    
    # Variables
    token_field = ft.TextField(
        label="GitHub Token",
        password=True,
        can_reveal_password=True,
        width=600,
        border_radius=8,
        bgcolor="white",
    )
    
    username_field = ft.TextField(
        label="GitHub Username",
        width=600,
        border_radius=8,
        bgcolor="white",
    )
    
    repo_name_field = ft.TextField(
        label="Repository Name",
        width=600,
        border_radius=8,
        bgcolor="white",
    )
    
    description_field = ft.TextField(
        label="Description (Optional)",
        width=600,
        multiline=True,
        min_lines=2,
        max_lines=3,
        border_radius=8,
        bgcolor="white",
    )
    
    private_checkbox = ft.Checkbox(
        label="Private Repository",
        value=False,
    )
    
    output_text = ft.TextField(
        label="Output",
        multiline=True,
        read_only=True,
        min_lines=10,
        max_lines=15,
        width=600,
        border_radius=8,
        bgcolor="#1e1e1e",
        color="white",
        text_style=ft.TextStyle(font_family="Consolas", size=11),
    )
    
    status_text = ft.Text(
        value="",
        size=14,
        weight=ft.FontWeight.BOLD,
    )
    
    def log_output(message):
        """Add message to output text area"""
        current_text = output_text.value or ""
        output_text.value = current_text + message + "\n"
        page.update()
    
    def create_repository(e):
        """Create GitHub repository using curl command"""
        # Validate inputs
        if not token_field.value or not token_field.value.strip():
            status_text.value = "Please enter your GitHub token"
            status_text.color = "red"
            page.update()
            return
        
        if not username_field.value or not username_field.value.strip():
            status_text.value = "Please enter your GitHub username"
            status_text.color = "red"
            page.update()
            return
        
        if not repo_name_field.value or not repo_name_field.value.strip():
            status_text.value = "Please enter a repository name"
            status_text.color = "red"
            page.update()
            return
        
        # Clear output and reset status
        output_text.value = ""
        status_text.value = "⏳ Creating repository..."
        status_text.color = "blue"
        create_btn.disabled = True
        page.update()
        
        log_output("Creating repository...")
        log_output(f"Repository name: {repo_name_field.value}")
        log_output(f"Description: {description_field.value or '(none)'}")
        log_output(f"Private: {private_checkbox.value}")
        log_output("")
        
        # Prepare JSON data
        repo_data = {
            "name": repo_name_field.value.strip(),
            "description": description_field.value.strip() if description_field.value else "",
            "private": private_checkbox.value
        }
        
        # Convert to JSON string
        json_data = json.dumps(repo_data)
        
        # Build curl command
        curl_cmd = [
            "curl",
            "-X", "POST",
            "-H", f"Authorization: token {token_field.value.strip()}",
            "-H", "Accept: application/vnd.github.v3+json",
            "-H", "Content-Type: application/json",
            "-d", json_data,
            "https://api.github.com/user/repos"
        ]
        
        log_output("Executing curl command...")
        log_output(f"Command: curl -X POST -H 'Authorization: token ***' ...")
        log_output("")
        
        def run_curl():
            try:
                # Execute curl command
                result = subprocess.run(
                    curl_cmd,
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                
                # Log output
                if result.stdout:
                    log_output("Response:")
                    log_output(result.stdout)
                
                if result.stderr:
                    log_output("Errors:")
                    log_output(result.stderr)
                
                # Check if successful
                if result.returncode == 0:
                    try:
                        response_data = json.loads(result.stdout)
                        if "html_url" in response_data:
                            repo_url = response_data["html_url"]
                            log_output("")
                            log_output("Repository created successfully!")
                            log_output(f"Repository URL: {repo_url}")
                            status_text.value = f"Success! Repository created: {repo_url}"
                            status_text.color = "green"
                        else:
                            log_output("")
                            log_output("Request completed, but unexpected response format")
                            status_text.value = "Request completed, but unexpected response format"
                            status_text.color = "orange"
                    except json.JSONDecodeError:
                        log_output("")
                        log_output("Could not parse response as JSON")
                        status_text.value = "Could not parse response as JSON"
                        status_text.color = "orange"
                else:
                    log_output("")
                    log_output("✗ Failed to create repository")
                    try:
                        error_data = json.loads(result.stdout)
                        if "message" in error_data:
                            error_msg = error_data["message"]
                            log_output(f"Error: {error_msg}")
                            status_text.value = f"Error: {error_msg}"
                            status_text.color = "red"
                        else:
                            status_text.value = "Failed to create repository. Check output for details."
                            status_text.color = "red"
                    except json.JSONDecodeError:
                        status_text.value = "Failed to create repository. Check output for details."
                        status_text.color = "red"
            
            except subprocess.TimeoutExpired:
                log_output("")
                log_output("✗ Request timed out")
                status_text.value = "Request timed out. Please try again."
                status_text.color = "red"
            
            except FileNotFoundError:
                log_output("")
                log_output("✗ curl command not found")
                status_text.value = "curl command not found. Please install curl."
                status_text.color = "red"
            
            except Exception as ex:
                log_output("")
                log_output(f"✗ Unexpected error: {str(ex)}")
                status_text.value = f"Unexpected error: {str(ex)}"
                status_text.color = "red"
            
            finally:
                create_btn.disabled = False
                page.update()
        
        # Run curl in a separate thread to avoid blocking UI
        threading.Thread(target=run_curl, daemon=True).start()
    
    # Create button
    create_btn = ft.ElevatedButton(
        text="Create Repository",
        on_click=create_repository,
        width=600,
        height=50,
        style=ft.ButtonStyle(
            bgcolor="#238636",
            color="white",
            shape=ft.RoundedRectangleBorder(radius=8),
        ),
    )
    
    # Instructions card
    instructions_card = ft.Card(
        content=ft.Container(
            content=ft.Column(
                [
                    ft.Text(
                        "📝 Instructions",
                        size=16,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Divider(),
                    ft.Text(
                        "1. Get your GitHub Personal Access Token from:",
                        size=12,
                    ),
                    ft.Text(
                        "   https://github.com/settings/tokens",
                        size=12,
                        color="blue",
                    ),
                    ft.Text(
                        "2. Enter your GitHub username and token",
                        size=12,
                    ),
                    ft.Text(
                        "3. Enter the repository name and optional description",
                        size=12,
                    ),
                    ft.Text(
                        "4. Check 'Private Repository' if you want a private repo",
                        size=12,
                    ),
                    ft.Text(
                        "5. Click 'Create Repository' to create your repo",
                        size=12,
                    ),
                ],
                spacing=5,
            ),
            padding=15,
        ),
        elevation=2,
    )
    
    # Build UI
    page.add(
        ft.Container(
            content=ft.Column(
                [
                    ft.Row(
                        [ft.Text(
                            "🚀 GitHub Repository Creator",
                            size=28,
                            weight=ft.FontWeight.BOLD,
                            color="#238636",
                        )],
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                    ft.Divider(height=20, color="transparent"),
                    token_field,
                    username_field,
                    repo_name_field,
                    description_field,
                    private_checkbox,
                    ft.Divider(height=10, color="transparent"),
                    create_btn,
                    status_text,
                    ft.Divider(height=10, color="transparent"),
                    output_text,
                    ft.Divider(height=10, color="transparent"),
                    instructions_card,
                ],
                spacing=10,
                scroll=ft.ScrollMode.AUTO,
            ),
        ),
    )


if __name__ == "__main__":
    ft.app(target=main)
