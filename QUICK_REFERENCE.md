# HL7 Parser - Quick Reference

## Recent Updates ✨

### Version 1.1 Changes
- ✅ **Error Highlighting**: Validation errors now highlight problem segments in RED
- ✅ **Reduced Title Space**: Smaller title for more workspace
- ✅ **Auto-Expand Errors**: Segments with errors automatically expand
- ✅ **Clear Highlights**: Errors clear when re-parsing

---

## Quick Start (30 seconds)

1. **Run**: `python run_hl7_parser.py`
2. **Click**: "📋 Load Sample" button
3. **Click**: "🔍 Parse Message"
4. **Click**: "✓ Validate" to check message
5. **Explore**: Expand/collapse tree nodes

---

## Error Highlighting Feature 🔴

### How It Works
1. Parse your HL7 message first
2. Click **"✓ Validate"** button (or press `Ctrl+V`)
3. If errors found:
   - Problem segments turn **RED**
   - Error segments auto-expand
   - Error count shown in status bar
4. Fix errors and validate again

### Visual Indicators

**Valid Message:**
```
✅ Green dialog: "HL7 message is valid!"
   No red highlighting
```

**Invalid Message:**
```
❌ Error dialog with error list
🔴 Red background on problem segments
🔴 Dark red text on problem segments
```

### Example

**Input (Invalid):**
```
BAD|^~\&|Should be MSH
PID|||12345||DOE^JOHN
```

**After Validate:**
```
🔴 Segment 1: BAD (Unknown Segment)  ← RED HIGHLIGHT
     └─ Error: Message must start with MSH segment

   Segment 2: PID (Patient Identification)  ← Normal color
```

---

## Common Validation Errors

| Error Message | Meaning | Fix |
|---------------|---------|-----|
| "Message must start with MSH" | First segment isn't MSH | Change first segment to MSH |
| "Segment X is too short" | Segment < 3 characters | Add proper segment content |
| "Segment X has invalid type" | Non-alphabetic segment ID | Use valid 3-letter code |
| "Missing field separator" | No pipe (|) after segment ID | Add pipe after segment name |
| "Message is empty" | No content | Add HL7 message content |

---

## UI Overview

```
┌────────────────────────────────────────────┐
│  HL7 Message Parser & Tree Viewer         │  ← Smaller title (v1.1)
├────────────────────────────────────────────┤
│  [Load] [Parse] [Validate] [Clear] [Sample]│
├──────────────────┬─────────────────────────┤
│ Input Area       │  Tree View              │
│                  │  ▼ Segment 1: MSH       │
│  Paste HL7       │    ├─ Field 1: |        │
│  message here    │    └─ Field 2: ^~\&     │
│                  │  🔴 Segment 2: ERR (RED)│  ← Error highlight
└──────────────────┴─────────────────────────┘
```

---

## Workflow

### Standard Workflow
```
1. Load/Paste Message
   ↓
2. Parse Message (🔍)
   ↓
3. View Tree Structure
   ↓
4. Validate (✓)
   ↓
5. Check for RED highlights
   ↓
6. Fix errors if needed
   ↓
7. Parse again
```

### Validation-First Workflow
```
1. Load/Paste Message
   ↓
2. Validate (✓) - Shows errors
   ↓
3. Fix errors in input
   ↓
4. Parse Message (🔍)
   ↓
5. Validate again until ✅
```

---

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `Ctrl+O` | Open file |
| `Ctrl+S` | Save output |
| `Ctrl+V` | **Validate** (shows errors) |
| `Ctrl+L` | Clear all |
| `Ctrl+Q` | Quit |

---

## File Formats Supported

### Input
- `.hl7` files
- `.txt` files
- Clipboard paste

### Output
- Text format with full tree structure
- Includes all position information

---

## Sample Files Included

1. **sample_valid_oru.hl7** - Valid lab result message
2. **sample_invalid.hl7** - Invalid message (for testing validation)

Load these to test the error highlighting feature!

---

## Tips

### 💡 Tip 1: Validate Before Parsing
If your message might have errors, click **Validate** first to see what's wrong before parsing.

### 💡 Tip 2: Clear Old Highlights
Highlights clear automatically when you:
- Parse a new message
- Click Validate again

### 💡 Tip 3: Expand Error Segments
Error segments auto-expand when validation fails, so you can see field-level details.

### 💡 Tip 4: Use Position Numbers
Position numbers help you find exact location of data in original message - useful for debugging.

### 💡 Tip 5: Check Status Bar
The status bar shows:
- Parse success/failure
- Number of validation errors
- Current operation status

---

## Understanding Delimiters

HL7 uses these delimiters (defined in MSH-2):

| Symbol | Name | Purpose |
|--------|------|---------|
| `|` | Field separator | Separates fields |
| `^` | Component separator | Separates components |
| `~` | Repetition separator | Separates repeating values |
| `\` | Escape character | Escapes special characters |
| `&` | Subcomponent separator | Separates subcomponents |

**Example:**
```
MSH|^~\&|  ← | is field separator, ^~\& are encoding characters
           ↑
           Field separator (always pipe)
```

---

## Color Coding

| Color | Meaning |
|-------|---------|
| **White** | Normal segment (no errors) |
| **Light Gray** | Alternating row (no errors) |
| **Light Red** | Segment with validation error |
| **Dark Red** | Error text color |

---

## Troubleshooting

**Q: Why aren't segments red after parsing?**  
A: Red highlights only appear after clicking **Validate**. Parse first, then Validate.

**Q: Can I clear the red highlights?**  
A: Yes! Either:
- Parse the message again, or
- Click Validate again (they'll reset)

**Q: What if the entire tree is red?**  
A: This means a critical error like "empty message" or "doesn't start with MSH"

**Q: How do I fix validation errors?**  
A: Check the error dialog for specific issues, fix them in the input area, then parse and validate again.

---

## Version History

**v1.1** (Current)
- Added error highlighting in red
- Reduced title bar space
- Auto-expand error segments
- Improved validation feedback

**v1.0** (Initial)
- HL7 message parsing
- Tree visualization
- Position tracking
- Basic validation

---

## Need Help?

1. Check **Help** tab in application
2. Review **USER_GUIDE.md** for detailed information
3. Try the sample messages
4. Look at error messages in the dialog
5. Check status bar for hints

---

**Happy HL7 Parsing! 🏥📊**
