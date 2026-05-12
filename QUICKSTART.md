# 🚀 Quick Start Guide - Nepal Tourism RAG Guide

Get up and running in **less than 2 minutes**!

## Prerequisites

- ✅ Python 3.10 or higher
- ✅ Git (to clone the repository)
- ✅ Groq API key (get it free at https://console.groq.com)

## Step 1: Clone & Navigate

```bash
git clone <your-repo-url>
cd nepal-tourism-rag-guide
```

## Step 2: Configure API Key

Edit the `.env` file and add your Groq API key:

```bash
nano .env  # or use your favorite editor
```

Change this line:

```env
OPENAI_API_KEY=your_groq_api_key_here
```

To:

```env
OPENAI_API_KEY=gsk_your_actual_key_here
```

Save and exit.

## Step 3: Start the Application

```bash
./start.sh
```

That's it! The script will:

1. ✅ Create virtual environment
2. ✅ Install all dependencies
3. ✅ Set up the database
4. ✅ Start API server (port 8000)
5. ✅ Start frontend (port 8501)

## Step 4: Access the Application

Open your browser to:

**🌐 Frontend**: http://localhost:8501

You should see the Nepal Tourism RAG Guide interface!

## Step 5: Try It Out!

In the chat input at the bottom, try:

```
Plan a 10-day trek in Annapurna
```

or

```
What's the best time to visit Nepal?
```

## 🛑 To Stop

Press `Ctrl+C` in the terminal, or run:

```bash
./stop.sh
```

## 📚 Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md) if you encounter issues
- Review [SUCCESS_REPORT.md](SUCCESS_REPORT.md) for architecture details

## 🆘 Common Issues

### "Port already in use"

```bash
./stop.sh  # Stop any running instances
./start.sh # Start fresh
```

### "Module not found"

```bash
source venv/bin/activate
pip install -r requirements.txt
```

### "API key not configured"

Make sure you've added your Groq API key to both:

- `.env` file
- `src/frontend/.streamlit/secrets.toml`

---

**Need help?** Check the [TROUBLESHOOTING.md](TROUBLESHOOTING.md) guide!

**Enjoy your Nepal adventure!** 🏔️🇳🇵
