# Deployment Guide for MatchOracle

This guide explains how to deploy MatchOracle as a web application on Heroku.

## Prerequisites

Before deploying, make sure you have:

1. **Heroku Account**: Sign up at [https://signup.heroku.com/](https://signup.heroku.com/)
2. **Heroku CLI**: Install from [https://devcenter.heroku.com/articles/heroku-cli](https://devcenter.heroku.com/articles/heroku-cli)
3. **Git**: Already installed if you're working with this repository

## Deployment Files

The following files are required for Heroku deployment (already created):

- **`Procfile`**: Tells Heroku how to run your application
- **`runtime.txt`**: Specifies Python version
- **`requirements.txt`**: Lists all Python dependencies
- **`app.py`**: Flask application entry point

## Step 1: Install Heroku CLI

### macOS
```bash
brew tap heroku/brew && brew install heroku
```

### Ubuntu/Debian
```bash
curl https://cli-assets.heroku.com/install.sh | sh
```

### Windows
Download installer from [https://devcenter.heroku.com/articles/heroku-cli](https://devcenter.heroku.com/articles/heroku-cli)

## Step 2: Login to Heroku

```bash
heroku login
```

This will open a browser window for authentication.

## Step 3: Create Heroku Application

```bash
# Navigate to your project directory
cd /path/to/MatchOracle

# Create a new Heroku app (replace 'your-app-name' with a unique name)
heroku create matchoracle-predictor

# Or let Heroku generate a random name
heroku create
```

The command will output your app's URL, something like:
```
https://matchoracle-predictor.herokuapp.com/
```

## Step 4: Configure Environment Variables (Optional)

If you have API keys or secret configurations:

```bash
heroku config:set FLASK_ENV=production
heroku config:set SECRET_KEY=your-secret-key-here
```

## Step 5: Deploy to Heroku

### Method 1: Deploy from Git (Recommended)

```bash
# Make sure all changes are committed
git add .
git commit -m "feat: add web deployment configuration"

# Push to Heroku
git push heroku claude/match-prediction-model-1MmA1:main
```

**Note**: You're pushing from your branch `claude/match-prediction-model-1MmA1` to Heroku's `main` branch.

### Method 2: Deploy from GitHub

1. Go to your Heroku dashboard: [https://dashboard.heroku.com](https://dashboard.heroku.com)
2. Select your app
3. Go to "Deploy" tab
4. Choose "GitHub" as deployment method
5. Connect your repository
6. Enable automatic deploys (optional)
7. Click "Deploy Branch"

## Step 6: Verify Deployment

```bash
# Check if app is running
heroku ps

# Open your app in browser
heroku open

# View logs if something goes wrong
heroku logs --tail
```

## Step 7: Scale Your Application

By default, Heroku runs one web dyno. You can scale if needed:

```bash
# Check current dynos
heroku ps

# Scale up (costs money beyond free tier)
heroku ps:scale web=2

# Scale down to free tier
heroku ps:scale web=1
```

## Troubleshooting

### Issue: Application Error or "503 Service Unavailable"

Check the logs:
```bash
heroku logs --tail
```

Common causes:
- Missing dependencies in `requirements.txt`
- Wrong Python version in `runtime.txt`
- Port not correctly configured (app must use PORT environment variable)

### Issue: Slug Size Too Large

Heroku has a 500MB limit. If exceeded:

1. Remove unused dependencies from `requirements.txt`
2. Add large files to `.gitignore`
3. Use `.slugignore` to exclude files from deployment

Create `.slugignore`:
```
*.md
docs/
tests/
notebooks/
.git/
```

### Issue: Model Training Takes Too Long on Startup

If the app times out during startup:

1. **Pre-train the model locally**:
   ```bash
   python train_model.py
   ```

2. **Commit the trained model**:
   ```bash
   git add data/models/*.pkl
   git commit -m "Add pre-trained model"
   git push heroku main
   ```

3. **Modify app.py** to skip training if model exists (already implemented)

### Issue: Build Failed - Dependency Conflicts

Try updating versions in `requirements.txt`:
```bash
# Update all packages locally first
pip install --upgrade -r requirements.txt

# Test locally
python app.py

# If works, commit and deploy
git add requirements.txt
git commit -m "fix: update dependencies"
git push heroku main
```

## Local Testing Before Deployment

Always test locally before deploying:

```bash
# Install dependencies
pip install -r requirements.txt

# Train model (if not already trained)
python train_model.py

# Run Flask app
python app.py

# Or with gunicorn (production server)
gunicorn app:app

# Visit http://localhost:5000 in your browser
```

## Environment-Specific Settings

### Development
```bash
export FLASK_ENV=development
export FLASK_DEBUG=1
python app.py
```

### Production (Heroku)
- Flask automatically runs in production mode
- Debug is disabled
- Uses gunicorn WSGI server
- PORT is assigned by Heroku

## Monitoring Your App

### View Logs
```bash
# Real-time logs
heroku logs --tail

# Last 200 lines
heroku logs -n 200
```

### Check App Status
```bash
heroku ps
heroku apps:info
```

### Restart App
```bash
heroku restart
```

## Updating Your Deployment

When you make changes:

```bash
# Make your changes
# ...

# Commit changes
git add .
git commit -m "feat: add new feature"

# Push to Heroku
git push heroku claude/match-prediction-model-1MmA1:main

# Check deployment
heroku logs --tail
```

## Cost Management

### Free Tier Limits
- 550-1000 free dyno hours per month
- Apps sleep after 30 minutes of inactivity
- Wake up automatically when accessed (takes ~10-30 seconds)

### Keep App Awake (Optional)
Use services like:
- [Kaffeine](https://kaffeine.herokuapp.com/)
- [UptimeRobot](https://uptimerobot.com/)

These ping your app periodically to prevent sleeping.

### Upgrade to Paid Tier
For production apps:
```bash
heroku ps:resize web=hobby
# Costs $7/month, never sleeps
```

## Database (Future Enhancement)

If you add PostgreSQL database:

```bash
# Add Heroku Postgres
heroku addons:create heroku-postgresql:hobby-dev

# Get database URL
heroku config:get DATABASE_URL

# Access database
heroku pg:psql
```

## Custom Domain (Optional)

To use your own domain:

```bash
# Add domain
heroku domains:add www.matchoracle.com

# Get DNS target
heroku domains

# Update your DNS provider with CNAME record
```

## Security Best Practices

1. **Never commit secrets**: Use environment variables
2. **Use HTTPS**: Heroku provides SSL by default
3. **Set SECRET_KEY**: For session security
4. **Rate limiting**: Add Flask-Limiter for API protection
5. **CORS**: Already configured with Flask-CORS

## Performance Optimization

1. **Enable caching**: Use Flask-Caching
2. **CDN for static files**: Use Cloudflare or AWS CloudFront
3. **Optimize model size**: Use model compression techniques
4. **Database indexing**: If using PostgreSQL

## Monitoring and Analytics

Add monitoring tools:
```bash
# Heroku Metrics (built-in)
heroku labs:enable log-runtime-metrics

# Or use third-party services
heroku addons:create newrelic
heroku addons:create papertrail
```

## Backup and Rollback

### Create Backup
```bash
# Heroku keeps automatic releases
heroku releases

# Rollback to previous release
heroku rollback v123
```

### Manual Backup
```bash
# Export trained models
heroku run "tar -czf models.tar.gz data/models/"
heroku ps:exec
# Download files
```

## Next Steps After Deployment

1. Test all features on production URL
2. Set up monitoring and alerts
3. Add custom domain (optional)
4. Enable automatic deployments from GitHub
5. Set up staging environment
6. Add performance monitoring

## Useful Commands Reference

```bash
# Deploy
git push heroku main

# View logs
heroku logs --tail

# Restart app
heroku restart

# Open in browser
heroku open

# Run command on Heroku
heroku run python

# Access bash shell
heroku ps:exec

# Check dyno status
heroku ps

# Scale dynos
heroku ps:scale web=1

# Config vars
heroku config
heroku config:set KEY=value
heroku config:unset KEY

# Releases
heroku releases
heroku rollback v123
```

## Support and Resources

- **Heroku DevCenter**: [https://devcenter.heroku.com/](https://devcenter.heroku.com/)
- **Flask Documentation**: [https://flask.palletsprojects.com/](https://flask.palletsprojects.com/)
- **Heroku Status**: [https://status.heroku.com/](https://status.heroku.com/)
- **Community Support**: [https://help.heroku.com/](https://help.heroku.com/)

---

**Last Updated**: 2026-01-24
