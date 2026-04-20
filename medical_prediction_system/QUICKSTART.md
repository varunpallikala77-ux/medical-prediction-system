# 🚀 Quick Start Guide

## Get Your Medical Prediction System Running in 3 Steps

---

### Step 1: Install Python Dependencies

Open a terminal/command prompt in the project directory and run:

**For Linux/Mac:**
```bash
pip3 install -r requirements.txt
```

**For Windows:**
```bash
pip install -r requirements.txt
```

---

### Step 2: Start the Server

**Option A: Using the startup script (recommended)**

**Linux/Mac:**
```bash
./run.sh
```

**Windows:**
```bash
run.bat
```

**Option B: Manual start**
```bash
cd backend
python app.py
```

---

### Step 3: Open Your Browser

Navigate to: **http://localhost:5000**

---

## 🧪 Try These Examples

### Example 1: Clear Diagnosis
**Input:** `itching, skin rash, nodal skin eruptions, dischromic patches`
- Should predict **Fungal infection** with high confidence
- High discriminative power

### Example 2: Fail-Safe Triggered
**Input:** `fever, tiredness`
- Should **refuse to predict** (symptoms too common)
- Low discriminative power
- Provides suggestions

### Example 3: Digestive Issues
**Input:** `stomach pain, acidity, vomiting, ulcers on tongue`
- Should predict digestive condition
- Shows precautions and alternatives

---

## 📱 Features to Explore

1. **Try the example tags** - Click any tag below the input box
2. **Check discriminativeness scores** - See how input quality affects predictions
3. **Read the About page** - Learn about fail-safe intelligence
4. **View alternatives** - When prediction is made, see other possibilities

---

## ❓ Troubleshooting

### Server won't start?
- Make sure Python 3.8+ is installed: `python3 --version`
- Check if port 5000 is available
- Try: `pip3 install --upgrade flask pandas numpy`

### Can't access the website?
- Ensure the server shows "Running on http://0.0.0.0:5000"
- Try: `http://127.0.0.1:5000`
- Check your firewall settings

### Predictions not working?
- Check browser console (F12) for errors
- Verify all CSV files are in the `data/` folder
- Restart the server

---

## 🎯 What Makes This Special?

1. **Fail-Safe Mode**: Won't give misleading predictions
2. **Input Quality Score**: Tells you if symptoms are specific enough
3. **Transparent**: Always explains its decisions
4. **Responsible AI**: Designed with medical ethics in mind

---

## ⚠️ Remember

This is for **EDUCATIONAL PURPOSES ONLY**
- NOT a diagnostic tool
- NOT medical advice
- Always consult healthcare professionals

---

## 📧 Need Help?

Check the full README.md for detailed documentation, API specs, and architecture details.

---

**Enjoy exploring responsible AI in medical applications! 🏥**
