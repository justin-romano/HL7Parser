"""Build a complete field name lookup dictionary from hl7apy"""

from hl7apy.core import Segment
from hl7apy.parser import parse_segment

# Build a lookup dictionary for all common segments
field_names = {}

segment_types = ['MSH', 'EVN', 'PID', 'PD1', 'NK1', 'PV1', 'PV2', 'OBX', 'OBR', 'ORC', 
                 'QRD', 'QRF', 'QAK', 'ERR', 'ZQD', 'AL1', 'DG1', 'GT1', 'IN1', 'IN2',
                 'RXA', 'RXR', 'RXE', 'RXD', 'TQ1', 'FT1', 'NTE', 'SCH', 'AIL', 'AIP']

print("Building field name lookup from hl7apy...\n")

for seg_type in segment_types:
    try:
        # Create a test segment with many fields
        test_values = ['X'] * 30
        test_segment = seg_type + '|' + '|'.join(test_values)
        
        parsed = parse_segment(test_segment, version='2.5')
        
        field_names[seg_type] = {}
        
        for i, field in enumerate(parsed.children):
            field_num = int(field.name.split('_')[1])  # Extract number from PID_5 -> 5
            long_name = field.long_name if hasattr(field, 'long_name') else f'Field {field_num}'
            field_names[seg_type][field_num] = long_name
            
        print(f"{seg_type}: {len(field_names[seg_type])} fields")
        
    except Exception as e:
        print(f"{seg_type}: ERROR - {e}")

print("\n" + "="*60)
print("Sample field names:")
print("\nMSH fields:")
for i in range(1, min(13, len(field_names.get('MSH', {})) + 1)):
    print(f"  {i}: {field_names.get('MSH', {}).get(i, 'N/A')}")

print("\nPID fields:")
for i in range(1, min(15, len(field_names.get('PID', {})) + 1)):
    print(f"  {i}: {field_names.get('PID', {}).get(i, 'N/A')}")

print("\nQRD fields:")
for i in range(1, min(13, len(field_names.get('QRD', {})) + 1)):
    print(f"  {i}: {field_names.get('QRD', {}).get(i, 'N/A')}")

# Generate Python code for the dictionary
print("\n" + "="*60)
print("Python code to add to parser:\n")
print("# Auto-generated from hl7apy")
print("HL7APY_FIELD_NAMES = {")
for seg_type, fields in sorted(field_names.items()):
    print(f"    '{seg_type}': {{", end='')
    field_strs = [f"{num}: '{name}'" for num, name in sorted(fields.items())]
    print(', '.join(field_strs[:5]))  # Print first 5 for preview
    if len(field_strs) > 5:
        print(f"        # ... and {len(field_strs) - 5} more fields")
    print("    },")
print("}")
