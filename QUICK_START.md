# HL7 Parser - Quick Start Guide

## 🚀 Quick Start (5 minutes)

### Step 1: Install Dependencies
```bash
pip install PyQt5 hl7
```

### Step 2: Run the Application
```bash
python run_hl7_parser.py
```

### Step 3: Try It Out
1. Click **"Load Sample"** button
2. Click **"Parse Message"** button
3. Explore the tree structure!

## 📋 What You'll See

The application will show you:

```
├─ Segment 1: MSH (Message Header)
│   ├─ Field 1: Field Separator
│   ├─ Field 2: Encoding Characters
│   ├─ Field 3: Sending Application
│   │   └─ Value: "GHH LAB"
│   │   └─ Position: 9-16
│   └─ ...
└─ Segment 2: PID (Patient Identification)
    ├─ Field 5: Patient Name
    │   ├─ Component 1: Last Name
    │   ├─ Component 2: First Name
    │   └─ ...
    └─ ...
```

## 🎯 Key Features

### ✅ What It Does
- Parses HL7 v2.x messages
- Shows segments, fields, components in a tree
- Displays exact character positions
- Validates message format
- Supports all standard HL7 segments (MSH, PID, OBR, OBX, etc.)

### 📊 Tree View Columns
| Column | Description | Example |
|--------|-------------|---------|
| Element | Name/description | "Segment 1: MSH (Message Header)" |
| Value | Actual content | "GHH LAB" |
| Position | Character range | "9-16" |
| Type | Element type | "Segment", "Field", "Component" |
| Length | Character count | "7" |

## 🔍 Sample HL7 Message

```
MSH|^~\&|GHH LAB|ELAB-3|GHH OE|BLDG4|200202150930||ORU^R01|CNTRL-3456|P|2.4
PID|||PATID1234^5^M11||EVERYMAN^ADAM^A^III||19610615|M
OBR|1|845439^GHH OE|1045813^GHH LAB|1554-5^GLUCOSE^LN
OBX|1|SN|1554-5^GLUCOSE^LN||182|mg/dl|70_105|H|||F
```

**What This Message Contains:**
- Patient: EVERYMAN, ADAM (male, born June 15, 1961)
- Test: Glucose level
- Result: 182 mg/dl (High - above normal range of 70-105)

## 💡 Basic Usage

### Parse a Message
1. **Paste** your HL7 message in the left panel
2. Click **"Parse Message"**
3. **Explore** the tree on the right

### Load from File
1. Click **"Load HL7 File"**
2. Select your `.hl7` or `.txt` file
3. Click **"Parse Message"**

### Validate Format
1. Enter/load your message
2. Click **"Validate"**
3. See if there are any format errors

### Save Results
1. Parse your message
2. Go to **File > Save Parsed Output**
3. Choose location and save

## 🎨 Understanding Delimiters

HL7 uses special characters to separate data:

| Character | Name | Purpose | Example |
|-----------|------|---------|---------|
| `\|` | Pipe | Separates fields | `MSH\|field1\|field2` |
| `^` | Caret | Separates components | `EVERYMAN^ADAM^A` |
| `~` | Tilde | Separates repetitions | `ID1~ID2~ID3` |
| `\` | Backslash | Escape character | `\H\` for highlighting |
| `&` | Ampersand | Separates sub-components | `comp1&comp2` |

## 📂 Project Files

```
HL7Parser/
├── hl7_parser_enhanced.py    # Main GUI application
├── hl7_parser_core.py        # Core parsing logic
├── run_hl7_parser.py         # Application launcher
├── test_hl7_parser.py        # Command-line test script
├── requirements.txt          # Python dependencies
├── README.md                 # Project overview
├── USER_GUIDE.md            # Detailed user guide
└── QUICK_START.md           # This file
```

## 🧪 Testing Without GUI

Want to test the parser without the GUI?

```bash
python test_hl7_parser.py
```

This will:
- Load a sample message
- Validate it
- Parse it
- Show the structure in the terminal
- Display statistics

## ⌨️ Keyboard Shortcuts

- `Ctrl+O` - Open HL7 file
- `Ctrl+S` - Save parsed output
- `Ctrl+V` - Validate message
- `Ctrl+L` - Clear all
- `Ctrl+Q` - Exit application

## 🔧 Troubleshooting

### Application won't start?
```bash
# Check Python version (need 3.7+)
python --version

# Reinstall dependencies
pip install --upgrade PyQt5 hl7
```

### Parse fails?
- Make sure message starts with "MSH"
- Check delimiters are correct (|, ^, ~)
- Try the sample message first

### Missing features?
- Check that PyQt5 is properly installed
- Try restarting the application

## 📚 Learn More

- **USER_GUIDE.md** - Comprehensive documentation
- **README.md** - Project overview and setup
- **Test Script** - See `test_hl7_parser.py` for code examples

## 🎓 HL7 Resources

Want to learn more about HL7?
- HL7 International: https://www.hl7.org/
- HL7 v2.x Standard documentation
- Sample HL7 messages online

## 🚀 Next Steps

1. ✅ Parse the sample message
2. ✅ Try loading your own HL7 file
3. ✅ Explore the position numbers
4. ✅ Validate different message types
5. ✅ Export and save results

## 💬 Need Help?

If you run into issues:
1. Check the USER_GUIDE.md for detailed info
2. Try the test script to isolate problems
3. Verify your HL7 message format
4. Make sure all dependencies are installed

---

**Happy HL7 Parsing! 🎉**
