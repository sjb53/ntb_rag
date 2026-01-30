# Add this near the top of your app.py file
import streamlit as st
import os
from pathlib import Path

# Function to check and handle secrets
def check_and_setup_secrets():
    """Check if secrets are configured and set defaults if not"""
    secrets_path = Path(__file__).parent / ".streamlit" / "secrets.toml"
    
    # Create directory if it doesn't exist
    secrets_path.parent.mkdir(exist_ok=True)
    
    # Create default secrets file if it doesn't exist
    if not secrets_path.exists():
        default_secrets = """# Nepal Tourism RAG Guide - Secrets Configuration
API_URL = "http://localhost:8000"
OPENAI_API_KEY = "your-api-key-here"
"""
        
        with open(secrets_path, 'w') as f:
            f.write(default_secrets)
        
        st.warning(f"""
        ⚠️ **Created default secrets file**
        
        A default secrets.toml file has been created at:
        `{secrets_path}`
        
        Please edit this file with your actual API keys.
        """)

# Call this function at the start
check_and_setup_secrets()

# Then update the main() function to handle missing API_URL
def main():
    """Main application entry point"""
    # Check for API URL in secrets or environment
    api_url = None
    
    # Try to get from secrets first
    try:
        api_url = st.secrets.get("API_URL")
    except Exception:
        pass
    
    # If not in secrets, check environment variable
    if not api_url:
        api_url = os.environ.get("API_URL")
    
    # If still not found, ask user
    if not api_url:
        st.warning("""
        ⚠️ **API URL not configured**
        
        Please configure the API URL in one of these ways:
        """)
        
        # Show options
        option = st.radio(
            "Choose configuration method:",
            ["Enter manually", "Use default (localhost)", "Check secrets file"]
        )
        
        if option == "Enter manually":
            api_url = st.text_input("Enter API URL:", value="http://localhost:8000")
            if api_url:
                os.environ["API_URL"] = api_url
                st.success(f"API URL set to: {api_url}")
                st.rerun()
            return
        
        elif option == "Use default (localhost)":
            api_url = "http://localhost:8000"
            os.environ["API_URL"] = api_url
            st.success(f"Using default API URL: {api_url}")
            st.rerun()
            return
        
        else:  # Check secrets file
            secrets_path = Path(__file__).parent / ".streamlit" / "secrets.toml"
            st.info(f"""
            Please check your secrets file at:
            `{secrets_path}`
            
            Make sure it contains at least:
            ```toml
            API_URL = "http://localhost:8000"
            ```
            """)
            if st.button("Create default secrets file"):
                check_and_setup_secrets()
                st.rerun()
            return
    
    # Run the application with the configured API URL
    app = NepalTourismGuide()
    app.run()