# Heroku Deployment Quick Start

Deploy MatchOracle to Heroku in 5 minutes!

## Prerequisites

- Heroku account (free): [Sign up here](https://signup.heroku.com/)
- Heroku CLI installed: [Download here](https://devcenter.heroku.com/articles/heroku-cli)

## Quick Deployment Steps

### 1. Login to Heroku
```bash
heroku login
```

### 2. Create Heroku App
```bash
# Create with custom name
heroku create matchoracle-yourname

# Or let Heroku generate a name
heroku create
```

### 3. Push Your Code
```bash
# Make sure you're in the project directory
cd /path/to/MatchOracle

# Push to Heroku (from your branch)
git push heroku claude/match-prediction-model-1MmA1:main
```

### 4. Wait for Build
Heroku will:
- Install Python 3.11
- Install all dependencies
- Train the ML model
- Start the web server

This takes 3-5 minutes.

### 5. Open Your App
```bash
heroku open
```

## What You'll See

1. Beautiful web interface
2. Team selection dropdowns
3. Match prediction with probabilities
4. Interactive results visualization

## Example URL

Your app will be available at:
```
https://matchoracle-yourname.herokuapp.com/
```

## Test the App

1. Select two teams (e.g., Brazil vs Argentina)
2. Check "Neutral Venue" if applicable
3. Click "Predict Match"
4. See probabilities for Win/Draw/Loss

## View Logs

If something goes wrong:
```bash
heroku logs --tail
```

## Common Issues

### Build Failed
- Check Python version in `runtime.txt`
- Verify `requirements.txt` dependencies

### App Crashed
```bash
heroku logs --tail
# Look for error messages
```

### Slow First Load
- Free tier apps sleep after 30 min inactivity
- First request wakes the app (takes ~10-30 seconds)
- Subsequent requests are fast

## Keep App Awake

Free tier apps sleep. To keep awake:
- Use [Kaffeine](https://kaffeine.herokuapp.com/)
- Upgrade to Hobby dyno ($7/month)

## Update Your App

After making changes:
```bash
git add .
git commit -m "Update app"
git push heroku claude/match-prediction-model-1MmA1:main
```

## Need Help?

See full [Deployment Guide](deployment.md) for detailed instructions.

---

Happy Deploying! ⚽
