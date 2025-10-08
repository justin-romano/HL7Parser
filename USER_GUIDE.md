# HL7 Parser User Guide

## Table of Contents
1. [Getting Started](#getting-started)
2. [Application Interface](#application-interface)
3. [Features](#features)
4. [How to Use](#how-to-use)
5. [Understanding HL7 Structure](#understanding-hl7-structure)
6. [Troubleshooting](#troubleshooting)

## Getting Started

### Installation

1. Make sure Python 3.7+ is installed on your system
2. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running the Application

**GUI Version:**
```bash
python run_hl7_parser.py
```

**Command-line Test:**
```bash
python test_hl7_parser.py
```

## Application Interface

### Main Window

The application has two main sections:

1. **Left Panel - Input Area**
   - Paste or load HL7 messages
   - Shows character and line count
   - Supports multi-line HL7 messages

2. **Right Panel - Tree View**
   - Hierarchical display of parsed HL7 structure
   - Shows segments, fields, and components
   - Displays position information for each element

### Toolbar Buttons

- **📁 Load HL7 File**: Open an HL7 file from disk
- **🔍 Parse Message**: Parse the HL7 message and display structure
- **✓ Validate**: Check if the message follows HL7 format rules
- **🗑️ Clear**: Clear all content
- **📋 Load Sample**: Load a sample HL7 message for testing

### Menu Bar

**File Menu:**
- Open HL7 File (Ctrl+O)
- Save Parsed Output (Ctrl+S)
- Exit (Ctrl+Q)

**Edit Menu:**
- Clear All (Ctrl+L)

**Tools Menu:**
- Validate Message (Ctrl+V)

**Help Menu:**
- About

## Features

### 1. HL7 Message Parsing

The parser supports:
- **HL7 v2.x messages** (all versions)
- **All standard segments**: MSH, PID, OBR, OBX, PV1, NK1, etc.
- **Multiple field delimiters**: | (pipe), ^ (caret), ~ (tilde), & (ampersand)
- **Encoding character detection** from MSH segment

### 2. Tree Visualization

The tree view displays:
- **Element Name**: Segment/Field/Component identifier with description
- **Value**: Actual content (truncated if too long, hover for full text)
- **Position**: Character range in original message (e.g., "0-75")
- **Type**: Element type (Segment/Field/Component)
- **Length**: Character length of the value

### 3. Position Tracking

Every element shows its exact position in the original message:
- Start position (0-indexed)
- End position
- Useful for debugging and validation

### 4. Message Validation

Validates:
- Presence of MSH segment
- Proper field separators
- Segment structure
- Encoding characters

### 5. Field Descriptions

The parser provides descriptive names for common fields:

**MSH Segment:**
- Field 1: Field Separator
- Field 2: Encoding Characters
- Field 3: Sending Application
- Field 4: Sending Facility
- Field 9: Message Type
- Field 10: Message Control ID
- etc.

**PID Segment:**
- Field 3: Patient Identifier List
- Field 5: Patient Name
- Field 7: Date/Time of Birth
- Field 8: Administrative Sex
- Field 11: Patient Address
- etc.

**OBR Segment:**
- Field 1: Set ID
- Field 2: Placer Order Number
- Field 3: Filler Order Number
- Field 4: Universal Service Identifier
- etc.

**OBX Segment:**
- Field 2: Value Type
- Field 3: Observation Identifier
- Field 5: Observation Value
- Field 6: Units
- etc.

## How to Use

### Basic Workflow

1. **Load Message**
   - Paste HL7 text directly into the input area
   - OR click "Load HL7 File" to load from a file
   - OR click "Load Sample" to use a pre-loaded example

2. **Parse Message**
   - Click "Parse Message" button
   - The tree view will populate with the parsed structure
   - Statistics will show at the bottom

3. **Explore Structure**
   - Click arrows to expand/collapse tree nodes
   - Hover over values to see full content
   - Check position numbers to locate elements in original message

4. **Validate (Optional)**
   - Click "Validate" to check message format
   - Errors will be displayed if any

5. **Save Results**
   - Use File > Save Parsed Output to export the tree structure

### Example: Parsing a Lab Result (ORU^R01)

```
MSH|^~\&|GHH LAB|ELAB-3|GHH OE|BLDG4|200202150930||ORU^R01|CNTRL-3456|P|2.4
PID|||PATID1234^5^M11||EVERYMAN^ADAM^A^III||19610615|M
OBR|1|845439^GHH OE|1045813^GHH LAB|1554-5^GLUCOSE^LN
OBX|1|SN|1554-5^GLUCOSE^LN||182|mg/dl|70_105|H|||F
```

This message contains:
- **MSH**: Message header with sender/receiver info
- **PID**: Patient identification (EVERYMAN, ADAM)
- **OBR**: Order for glucose test
- **OBX**: Result showing glucose level of 182 mg/dl (High)

## Understanding HL7 Structure

### Hierarchy

```
Message
└── Segments (MSH, PID, OBR, OBX)
    └── Fields (separated by |)
        └── Components (separated by ^)
            └── Sub-components (separated by &)
```

### Standard Delimiters

- **Field Separator**: `|` (pipe)
- **Component Separator**: `^` (caret)
- **Repetition Separator**: `~` (tilde)
- **Escape Character**: `\` (backslash)
- **Sub-component Separator**: `&` (ampersand)

### Common Segments

| Segment | Description | Purpose |
|---------|-------------|---------|
| MSH | Message Header | Required first segment, contains message metadata |
| EVN | Event Type | Describes the trigger event |
| PID | Patient Identification | Patient demographic information |
| PV1 | Patient Visit | Visit/encounter information |
| OBR | Observation Request | Order information |
| OBX | Observation Result | Observation/result data |
| NK1 | Next of Kin | Family/emergency contact |
| AL1 | Allergy Information | Patient allergies |
| DG1 | Diagnosis | Diagnosis information |

### Reading Position Numbers

Position format: `START-END`

Example: `Position: 76-312`
- Element starts at character 76
- Element ends at character 312
- Length = 312 - 76 = 236 characters

This is useful for:
- Locating specific data in the original message
- Debugging parsing issues
- Understanding message structure

## Troubleshooting

### Common Issues

**1. "Message must start with MSH segment"**
- Solution: Ensure the first line starts with "MSH"
- Check for hidden characters or whitespace before MSH

**2. "Parse failed" or empty tree**
- Check if the message uses standard delimiters (|, ^, ~)
- Verify line endings (should be \r or \n)
- Ensure encoding characters match MSH field 2

**3. Components not showing**
- Verify component separator (^) is present
- Check if MSH field 2 contains the correct encoding characters

**4. Position numbers seem wrong**
- This may occur if the message has been reformatted
- Use the original message without modification

**5. GUI doesn't start**
- Verify PyQt5 is installed: `pip list | grep PyQt5`
- Check Python version: `python --version` (need 3.7+)
- Try running test script: `python test_hl7_parser.py`

### Getting Help

If you encounter issues:
1. Try the command-line test to isolate GUI vs parsing issues
2. Check the sample messages work correctly
3. Validate your HL7 message format
4. Ensure all dependencies are installed

## Advanced Features

### File Import/Export

**Supported file formats:**
- `.hl7` - HL7 message files
- `.txt` - Text files containing HL7 messages

**Export options:**
- Save parsed tree structure as formatted text
- Includes all segments, fields, components with positions

### Keyboard Shortcuts

- `Ctrl+O` - Open file
- `Ctrl+S` - Save output
- `Ctrl+L` - Clear all
- `Ctrl+V` - Validate message
- `Ctrl+Q` - Exit

### Command-Line Testing

For automated testing or batch processing:

```python
from hl7_parser_core import HL7MessageParser

parser = HL7MessageParser()
parsed = parser.parse_message(your_hl7_message)
errors = parser.validate_message(your_hl7_message)
```

## Best Practices

1. **Always validate** messages before parsing
2. **Keep original messages** unchanged for accurate position tracking
3. **Use sample messages** to understand the structure first
4. **Check position numbers** to verify parsing accuracy
5. **Export results** for documentation or analysis

## Tips for HL7 Development

1. **Understanding Field Numbers**: Field numbers start at 1, but some segments (like MSH) have special numbering
2. **Empty Fields**: Empty fields are valid and shown with empty values
3. **Repeating Fields**: Look for the ~ separator
4. **Component Nesting**: Components can contain sub-components (use &)
5. **Message Types**: The MSH-9 field shows the message type (e.g., ORU^R01, ADT^A04)
