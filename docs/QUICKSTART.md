# Modern Grocy - Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Clone and Setup
```bash
git clone https://github.com/yourusername/Modern_Grocy.git
cd Modern_Grocy
make setup
```

### Step 2: Configure Environment
Edit the `.env` file that was created:
```bash
nano .env  # or use your preferred editor
```

You can leave the default values for now. We'll get the API key in Step 4.

### Step 3: Start the Application
```bash
make up
```

Wait for Docker to download images and start the containers (first time takes 2-3 minutes).

### Step 4: Configure Grocy and Get API Key

1. **Open Grocy in your browser:**
   - Go to: http://localhost:9283
   - Default login: `admin` / `admin`
   - ⚠️ **Important:** Change the default password!

2. **Generate API Key:**
   - Click on your username (top-right)
   - Go to "Manage API keys"
   - Click "Add"
   - Give it a name: "Modern Grocy"
   - Click "Create API key"
   - **Copy the generated key**

3. **Update Modern Grocy with the API key:**
   ```bash
   # Edit .env file
   nano .env
   
   # Update this line:
   GROCY_API_KEY=paste-your-api-key-here
   
   # Save and exit (Ctrl+X, then Y, then Enter)
   ```

4. **Restart Modern Grocy:**
   ```bash
   make restart
   ```

### Step 5: Start Using Modern Grocy! 🎉

Open your browser to: http://localhost:1050

The interface will automatically adapt to your device:
- **Phone**: Mobile-optimized view
- **Tablet**: Split-screen layout  
- **Desktop**: Full dashboard
- **Fridge**: Add `?appliance=true` to URL for large-button mode

## 📱 Test Different Views

### Mobile View
- Use your phone's browser or
- Resize your desktop browser window to < 768px width

### Tablet View
- Use a tablet or
- Resize browser window to 768px - 1024px width

### Desktop View
- Use any screen > 1024px width

### Appliance/Fridge View
- Visit: http://localhost:1050/?appliance=true
- Perfect for wall-mounted tablets or smart fridge displays!

## ✨ Quick Actions

### Add Your First Item
1. Search for a product or type a new one
2. Click "Add Item"
3. Adjust quantity with +/- buttons
4. Confirm!

### Use/Remove an Item
1. Click "Remove Item" or "Use Item"
2. Search for the product
3. Set quantity
4. Confirm!

### View Stock
Navigate to the Stock tab to see all your inventory.

## 🛠️ Common Commands

```bash
# View logs
make logs

# Stop services
make down

# Restart services
make restart

# Run tests
make test

# Clean everything (removes data!)
make clean
```

## 🆘 Troubleshooting

### Can't connect to Grocy?
```bash
# Check if containers are running
docker-compose ps

# View Grocy logs
docker-compose logs grocy
```

### API key not working?
1. Make sure you copied the complete API key
2. No spaces before/after the key in .env
3. Restart after updating: `make restart`

### Port already in use?
Edit `docker-compose.yml` and change the ports:
```yaml
modern-grocy:
  ports:
    - "1051:5000"  # Change 1051 to available port
```

### 401 Unauthorized Error?
1. You haven't configured the Grocy API key yet
2. Go back to Step 4 and generate an API key
3. Update .env with: `GROCY_API_KEY=your-key`
4. Run: `docker-compose restart modern-grocy`

## 📚 Next Steps

- Add your common grocery items
- Explore different device views
- Set up favorites for quick access
- Check out the full README.md for advanced features

## 🎯 Pro Tips

1. **Pin to Home Screen** (Mobile):
   - Opens Modern Grocy in full-screen mode
   - Feels like a native app!

2. **Use Favorites**:
   - Add frequently bought items to favorites
   - One-tap adding!

3. **Appliance Mode**:
   - Perfect for kitchen tablets
   - Auto-timeout returns to home screen
   - Large, easy-to-press buttons

4. **Backup Your Data**:
   - Grocy data is in Docker volume `grocy-data`
   - Backup regularly: `docker cp grocy:/config ./grocy-backup`

---

Need help? Open an issue on GitHub or check the full documentation in README.md
