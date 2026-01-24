# Data Management Quick Reference

## TL;DR

```bash
# Get real data (one command)
python get_real_data.py

# That's it! Now train and run:
python train_model.py
python app.py
```

## What Data Do We Use?

1. **International Football Results** (45,000+ matches since 1872)
2. **FIFA World Rankings** (200+ teams, historical rankings)
3. **World Cup Data** (All World Cup matches)

## Where Does Data Come From?

- **Source:** Public GitHub repositories (free, always available)
- **Size:** ~10MB total
- **Download time:** ~30 seconds
- **Auto-cached:** Downloads once, reuses locally

## Why Isn't Data in Git?

**Good question!** Here's why:

❌ **Bad approach:** Commit data to Git
- Repo becomes huge (slow clones)
- GitHub limits: 100MB per file
- Inefficient version control
- Slows down everyone

✅ **Good approach:** Download on demand
- Fast Git operations
- Always get latest data
- Easy to update sources
- No storage limits

## Directory Structure

```
data/
├── raw/           # Downloaded data (gitignored)
├── processed/     # Cleaned data (gitignored)
└── models/        # Trained models (gitignored)
```

## First Time Setup

```bash
# 1. Clone repo
git clone https://github.com/Eurus7895/MatchOracle
cd MatchOracle

# 2. Install dependencies
pip install -r requirements.txt

# 3. Get real data
python get_real_data.py
```

Done! Now you have:
- ✅ 45,000+ historical matches
- ✅ FIFA rankings for 200+ teams
- ✅ World Cup historical data
- ✅ Ready to train accurate models

## Deploying to Heroku

### Option 1: Auto-download (Slow First Deploy)

```bash
git push heroku main
# Data downloads automatically on first start
# Takes ~5-7 minutes first time
```

### Option 2: Pre-trained Model (Fast Deploy) ⭐

```bash
# 1. Train locally
python get_real_data.py
python train_model.py

# 2. Commit the trained model
git add data/models/*.pkl -f
git commit -m "Add pre-trained model"

# 3. Deploy (fast!)
git push heroku main
# Uses existing model, starts in ~30 seconds
```

## Updating Data

```bash
# Get latest data
python get_real_data.py

# Retrain model
python train_model.py
```

## What if Download Fails?

The system is smart - it falls back to sample data:

```
No real data found → Uses sample data → App still works!
```

To get real data, just run `python get_real_data.py`

## Data Sources

All data comes from reputable public sources:

1. **International Results**
   - Maintained by: Mart Jürisoo
   - Repo: https://github.com/martj42/international_results
   - Updated: Regularly with latest matches

2. **FIFA Rankings**
   - Same repository as above
   - Historical rankings since 1992
   - Updated monthly

3. **World Cup Data**
   - Maintained by: Joshua Fjelstul
   - Repo: https://github.com/jfjelstul/worldcup
   - Complete World Cup history

## For More Details

See full documentation: [docs/data_management.md](docs/data_management.md)

## Common Questions

**Q: Do I need to download data manually?**
A: No! Just run `python get_real_data.py`

**Q: Will this work on Heroku?**
A: Yes! Data downloads automatically on first deploy

**Q: How often should I update data?**
A: Monthly, or before major tournaments

**Q: Can I use my own data?**
A: Yes! Put CSV files in `data/raw/` following the schema

**Q: What if GitHub is down?**
A: App falls back to sample data, still works

**Q: Is this data accurate?**
A: Yes! From official records, verified by community

---

**Quick Start:** `python get_real_data.py` 🚀
