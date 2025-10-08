# HL7 Parser with Tree Widget Visualization

A professional Python application for parsing HL7 v2.x messages and displaying them in a hierarchical tree structure with position tracking and error highlighting.

![Version](https://img.shields.io/badge/version-1.1-blue)
![Python](https://img.shields.io/badge/python-3.7+-green)
![License](https://img.shields.io/badge/license-MIT-orange)

## ✨ Features

### Core Functionality
- **HL7 Message Parsing**: Parse standard HL7 v2.x messages into structured components
- **Tree Visualization**: Interactive tree widget showing hierarchical message structure
- **Position Tracking**: Exact character positions (start-end) for all elements
- **Delimiter Detection**: Automatic recognition of HL7 delimiters from MSH segment
- **Field Descriptions**: Descriptive names for common HL7 segments and fields

### Visual Features (v1.1)
- 🔴 **Error Highlighting**: Invalid segments highlighted in red after validation
- 📊 **Statistics Display**: Real-time count of segments, fields, and components
- 🎨 **Clean UI**: Compact title bar, alternating row colors, tooltips
- 📁 **File Support**: Load from files, save parsed output

### Message Types Supported
- ORU^R01 (Observation Result / Lab Results)
- ADT^A01-A08 (Patient Administration)
- ORM^O01 (Order Message)
- And all standard HL7 v2.x message types

## 🚀 Quick Start

### Installation

1. **Clone or download** this repository

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

   Or manually:
   ```bash
   pip install PyQt5 hl7
   ```

### Running the Application

**Option 1: Using launcher script**
```bash
python run_hl7_parser.py
```

**Option 2: Direct execution**
```bash
python hl7_parser_enhanced.py
```

**Option 3: Command-line testing**
```bash
python test_hl7_parser.py
```

## 📖 Usage

### Quick Workflow

1. **Load Sample Message**
   - Click "📋 Load Sample" button
   - Or load from file: "📁 Load HL7 File"
   - Or paste your own HL7 message

2. **Parse Message**
   - Click "🔍 Parse Message" button
   - View hierarchical structure in tree widget

3. **Validate Message** (NEW in v1.1)
   - Click "✓ Validate" button
   - Errors highlighted in RED 🔴
   - Error segments auto-expand

4. **Explore Results**
   - Expand/collapse tree nodes
   - View position information
   - Check field descriptions
   - Hover for full values

## 🎯 New in Version 1.1

### Error Highlighting Feature

When you click **Validate**, segments with errors are:
- **Highlighted in red** (light red background, dark red text)
- **Automatically expanded** to show details
- **Clearly identified** in the error dialog

**Example:**
```
Before Validate:          After Validate (if errors):
┌─────────────────┐      ┌─────────────────────────┐
│ Segment 1: MSH  │      │ 🔴 Segment 1: BAD      │ ← RED
│ Segment 2: PID  │      │    Segment 2: PID      │
└─────────────────┘      └─────────────────────────┘
```

### Reduced Title Space
Title bar is now more compact, giving you more workspace for content.

## 📂 File Structure

```
HL7Parser/
├── hl7_parser_enhanced.py    # Main GUI application (recommended)
├── hl7_parser_core.py         # Core parsing logic
├── hl7_parser_gui.py          # Simple GUI version
├── run_hl7_parser.py          # Launcher script
├── test_hl7_parser.py         # Command-line test script
├── requirements.txt           # Python dependencies
├── README.md                  # This file
├── QUICK_REFERENCE.md         # Quick reference guide
├── sample_valid_oru.hl7       # Sample valid message
└── sample_invalid.hl7         # Sample invalid message (for testing)
```
