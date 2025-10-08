"""
HL7 Message Parser - Core parsing functionality
Handles HL7 message parsing and structure analysis using python-hl7 library
"""

import re
import hl7
from typing import Dict, List, Any, Optional

# Try to import hl7apy for field metadata
try:
    from hl7apy.core import Segment as HL7apySegment
    HAS_HL7APY = True
except ImportError:
    HAS_HL7APY = False


class HL7Element:
    """Represents an HL7 element with position tracking"""
    
    def __init__(self, name: str, value: str, start_pos: int, end_pos: int, element_type: str):
        self.name = name
        self.value = value
        self.start_pos = start_pos
        self.end_pos = end_pos
        self.element_type = element_type
        self.children: List['HL7Element'] = []
    
    def add_child(self, child: 'HL7Element'):
        """Add a child element"""
        self.children.append(child)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for tree widget"""
        return {
            'name': self.name,
            'value': self.value,
            'position': f"{self.start_pos}-{self.end_pos}",
            'type': self.element_type,
            'children': [child.to_dict() for child in self.children]
        }


class HL7MessageParser:
    """Enhanced HL7 parser with detailed position tracking using python-hl7 library"""
    
    def __init__(self):
        self.field_separator = '|'
        self.component_separator = '^'
        self.repetition_separator = '~'
        self.escape_character = '\\'
        self.subcomponent_separator = '&'
        
        # Cache for field names from hl7apy to avoid re-parsing
        self._field_name_cache = {}
        
        # Common HL7 segment types and their meanings
        self.segment_descriptions = {
            'MSH': 'Message Header',
            'MSA': 'Message Acknowledgment',
            'ERR': 'Error',
            'SFT': 'Software Segment',
            'UAC': 'User Authentication Credential',
            'EVN': 'Event Type',
            'PID': 'Patient Identification',
            'PD1': 'Patient Additional Demographic',
            'PV1': 'Patient Visit',
            'PV2': 'Patient Visit - Additional Info',
            'DB1': 'Disability',
            'OBX': 'Observation Result',
            'OBR': 'Observation Request',
            'ORC': 'Common Order',
            'TQ1': 'Timing/Quantity',
            'TQ2': 'Timing/Quantity Relationship',
            'NTE': 'Notes and Comments',
            'AL1': 'Patient Allergy Information',
            'DG1': 'Diagnosis',
            'DRG': 'Diagnosis Related Group',
            'PR1': 'Procedures',
            'ROL': 'Role',
            'NK1': 'Next of Kin',
            'GT1': 'Guarantor',
            'IN1': 'Insurance',
            'IN2': 'Insurance Additional Info',
            'IN3': 'Insurance Additional Info - Cert',
            'ACC': 'Accident',
            'UB1': 'UB82',
            'UB2': 'UB92 Data',
            'ZQD': 'Custom Query Data',
            'QAK': 'Query Acknowledgment',
            'QRD': 'Query Definition',
            'QRF': 'Query Filter',
            'DSP': 'Display Data',
            'DSC': 'Continuation Pointer',
            'MRG': 'Merge Patient Information',
            'PDA': 'Patient Death and Autopsy',
            'RXA': 'Pharmacy Administration',
            'RXR': 'Pharmacy Route',
            'RXE': 'Pharmacy Encoded Order',
            'RXD': 'Pharmacy Dispense',
            'RXO': 'Pharmacy Prescription Order',
            'RXG': 'Pharmacy Give',
            'RXC': 'Pharmacy Component Order',
            'ODS': 'Dietary Orders',
            'ODT': 'Diet Tray Instructions',
            'FT1': 'Financial Transaction',
            'CTI': 'Clinical Trial Identification',
            'BLG': 'Billing',
            'ARQ': 'Appointment Request',
            'APR': 'Appointment Preferences',
            'SCH': 'Schedule Activity Information',
            'RGS': 'Resource Group',
            'AIS': 'Appointment Information',
            'AIG': 'Appointment Information - General',
            'AIL': 'Appointment Information - Location',
            'AIP': 'Appointment Information - Personnel',
            'AUT': 'Authorization Information',
            'CTD': 'Contact Data',
            'PRD': 'Provider Data',
            'PRT': 'Participation Information',
            'VAR': 'Variance',
            'TXA': 'Transcription Document Header',
            'OBR': 'Observation Request',
            'SPM': 'Specimen',
            'SAC': 'Specimen Container',
            'INV': 'Inventory Detail',
            'IPC': 'Imaging Procedure Control',
            'MFE': 'Master File Entry',
            'MFI': 'Master File Identification',
            'OM1': 'General Segment',
            'OM2': 'Numeric Observation',
            'OM3': 'Categorical Service/Test/Observation',
            'OM4': 'Observations that Require Specimens',
            'OM5': 'Observation Batteries',            'OM6': 'Observations that are Calculated',
            'OM7': 'Additional Basic Attributes'
        }
    
    def parse_message(self, message_text: str) -> List[Dict[str, Any]]:
        """Parse HL7 message using python-hl7 library and add position tracking"""
        if not message_text.strip():
            raise ValueError("Empty HL7 message")
        
        # Normalize line endings for parsing
        normalized_text = message_text.replace('\r\n', '\r').replace('\n', '\r')
        
        # Extract encoding characters from MSH segment
        self._extract_encoding_characters(normalized_text)
        
        try:
            # Use python-hl7 library to parse the message
            hl7_message = hl7.parse(normalized_text)
        except Exception as e:
            raise ValueError(f"Failed to parse HL7 message: {str(e)}")
          # Build tree data with position tracking
        parsed_elements = []
        current_pos = 0
        
        for segment_idx, hl7_segment in enumerate(hl7_message):
            # Get segment as string (don't strip to preserve position accuracy)
            segment_text = str(hl7_segment)
            if not segment_text.strip():
                continue
            
            # Find segment position in original text
            segment_start = normalized_text.find(segment_text, current_pos)
            if segment_start == -1:
                segment_start = current_pos
            segment_end = segment_start + len(segment_text)
            
            # Parse segment with position tracking
            parsed_segment = self._parse_segment_with_hl7(hl7_segment, segment_text, segment_start, segment_idx + 1)
            parsed_elements.append(parsed_segment.to_dict())
            
            current_pos = segment_end
        
        return parsed_elements
    
    def _extract_encoding_characters(self, message_text: str):
        """Extract encoding characters from MSH segment"""
        if len(message_text) < 8:
            return
        
        # MSH|^~\&|...
        if message_text.startswith('MSH'):
            self.field_separator = message_text[3]
            if len(message_text) >= 8:
                encoding_chars = message_text[4:8]
                if len(encoding_chars) >= 4:
                    self.component_separator = encoding_chars[0]
                    self.repetition_separator = encoding_chars[1]
                    self.escape_character = encoding_chars[2]
                    self.subcomponent_separator = encoding_chars[3]
    
    def _parse_segment(self, segment_text: str, segment_start: int, segment_number: int) -> HL7Element:
        """Parse a single HL7 segment"""
        if not segment_text:
            raise ValueError("Empty segment")
        
        # Extract segment type (first 3 characters)
        segment_type = segment_text[:3]
        segment_description = self.segment_descriptions.get(segment_type, 'Unknown Segment')
        segment_name = f"Segment {segment_number}: {segment_type} ({segment_description})"
        
        segment_element = HL7Element(
            name=segment_name,
            value=segment_text,
            start_pos=segment_start,
            end_pos=segment_start + len(segment_text),
            element_type='Segment'
        )
        
        # Split segment into fields
        fields = segment_text.split(self.field_separator)
        field_start = segment_start
        
        for field_idx, field_text in enumerate(fields):
            if field_idx == 0:  # Segment ID
                field_start += len(field_text) + 1  # +1 for separator
                continue
            
            field_end = field_start + len(field_text)
            field_element = self._parse_field(field_text, field_start, field_idx, segment_type)
            segment_element.add_child(field_element)
            
            field_start = field_end + 1  # +1 for separator
        
        return segment_element
    
    def _parse_segment_with_hl7(self, hl7_segment, segment_text: str, segment_start: int, segment_number: int) -> HL7Element:
        """Parse a single HL7 segment using python-hl7 library with position tracking"""
        if not segment_text:
            raise ValueError("Empty segment")
        
        # Extract segment type from hl7 library (more reliable)
        segment_type = str(hl7_segment[0]) if len(hl7_segment) > 0 else segment_text[:3]
        segment_description = self.segment_descriptions.get(segment_type, 'Unknown Segment')
        segment_name = f"Segment {segment_number}: {segment_type} ({segment_description})"
        
        segment_element = HL7Element(
            name=segment_name,
            value=segment_text,
            start_pos=segment_start,
            end_pos=segment_start + len(segment_text),
            element_type='Segment'
        )        # Parse fields using hl7 library's structure
        # MSH is special: MSH|^~\&|field3|field4|...
        # hl7 library includes: [0]=MSH, [1]=|, [2]=^~\&, [3]=field3, etc.
        # Field 1 (|) has NO separator after it, Field 2 (^~\&) has a separator after it
        
        if segment_type == 'MSH':
            field_start = segment_start
            
            for field_idx, hl7_field in enumerate(hl7_segment):
                if field_idx == 0:  # Segment ID "MSH"
                    field_start += len(str(hl7_field))  # Move past "MSH" (no separator after)
                    continue
                
                field_text = str(hl7_field) if hl7_field else ""
                field_end = field_start + len(field_text)
                
                # Field number for MSH: idx 1 = field 1, idx 2 = field 2, idx 3 = field 3, etc.
                field_element = self._parse_field(field_text, field_start, field_idx, segment_type)
                segment_element.add_child(field_element)
                
                # Field 1 (|) doesn't have a separator after it, but field 2+ do
                if field_idx == 1:
                    field_start = field_end  # No separator after field separator
                else:
                    field_start = field_end + 1  # +1 for separator after other fields
        else:
            # Normal segment processing
            field_start = segment_start
            
            for field_idx, hl7_field in enumerate(hl7_segment):
                if field_idx == 0:  # Segment ID
                    field_start += len(str(hl7_field)) + 1  # +1 for separator
                    continue
                
                field_text = str(hl7_field) if hl7_field else ""
                field_end = field_start + len(field_text)
                field_element = self._parse_field(field_text, field_start, field_idx, segment_type)
                segment_element.add_child(field_element)
                
                field_start = field_end + 1  # +1 for separator
        
        return segment_element
    
    def _parse_field(self, field_text: str, field_start: int, field_number: int, segment_type: str) -> HL7Element:
        """Parse a single field"""
        field_name = self._get_field_name(segment_type, field_number)
        
        field_element = HL7Element(
            name=f"Field {field_number}: {field_name}",
            value=field_text,
            start_pos=field_start,
            end_pos=field_start + len(field_text),
            element_type='Field'
        )
          # Parse components if present
        if field_text and self.component_separator in field_text:
            components = field_text.split(self.component_separator)
            comp_start = field_start
            
            for comp_idx, comp_text in enumerate(components):
                if comp_text:  # Only add non-empty components
                    comp_end = comp_start + len(comp_text)
                    comp_element = HL7Element(
                        name=f"Component {comp_idx + 1}",
                        value=comp_text,
                        start_pos=comp_start,
                        end_pos=comp_end,
                        element_type='Component'
                    )
                    field_element.add_child(comp_element)
                
                comp_start += len(comp_text) + 1  # +1 for separator
        
        # Parse repetitions if present
        elif field_text and self.repetition_separator in field_text:
            repetitions = field_text.split(self.repetition_separator)
            rep_start = field_start
            
            for rep_idx, rep_text in enumerate(repetitions):
                if rep_text:
                    rep_end = rep_start + len(rep_text)
                    rep_element = HL7Element(
                        name=f"Repetition {rep_idx + 1}",
                        value=rep_text,
                        start_pos=rep_start,
                        end_pos=rep_end,
                        element_type='Repetition'
                    )
                    field_element.add_child(rep_element)
                
                rep_start += len(rep_text) + 1
        
        return field_element
    
    def _get_field_name(self, segment_type: str, field_number: int) -> str:
        """Get descriptive name for field based on segment type and field number using hl7apy"""
        
        # Check cache first
        cache_key = f"{segment_type}_{field_number}"
        if cache_key in self._field_name_cache:
            return self._field_name_cache[cache_key]
        
        # Try to get field name from hl7apy
        if HAS_HL7APY:
            try:
                # Import here to avoid issues if hl7apy not installed
                from hl7apy.parser import parse_segment
                
                # Build a test segment with actual data in the field we care about
                # This ensures hl7apy will parse that specific field
                field_values = ['X'] * field_number
                if segment_type == 'MSH':
                    # MSH is special: MSH|^~\&|...
                    test_segment_str = f"{segment_type}|^~\\&|" + "|".join(field_values[1:])
                else:
                    test_segment_str = f"{segment_type}|" + "|".join(field_values)
                
                parsed_seg = parse_segment(test_segment_str, version='2.5')
                
                # Find the field by matching the field number in the name
                # e.g., looking for PID_5 when field_number is 5
                target_field_name = f"{segment_type}_{field_number}"
                
                for field_obj in parsed_seg.children:
                    if field_obj.name == target_field_name:
                        long_name = field_obj.long_name if hasattr(field_obj, 'long_name') else ''
                        if long_name and long_name != 'None':
                            # Clean up the name: replace underscores and title case
                            cleaned_name = long_name.replace('_', ' ').title()
                            
                            # Cache the result
                            self._field_name_cache[cache_key] = cleaned_name
                            
                            return cleaned_name
                        break
                        
            except Exception as e:
                # Silently fall back to manual descriptions
                pass
        
        # Fallback to manual field descriptions for common segments
        field_descriptions = {
            'MSH': {
                1: 'Field Separator',
                2: 'Encoding Characters',
                3: 'Sending Application',
                4: 'Sending Facility',
                5: 'Receiving Application',
                6: 'Receiving Facility',
                7: 'Date/Time Of Message',
                8: 'Security',
                9: 'Message Type',
                10: 'Message Control ID',
                11: 'Processing ID',
                12: 'Version ID'
            },
            'PID': {
                1: 'Set ID',
                2: 'Patient ID (External)',
                3: 'Patient Identifier List',
                4: 'Alternate Patient ID',
                5: 'Patient Name',
                6: 'Mother\'s Maiden Name',
                7: 'Date/Time Of Birth',
                8: 'Administrative Sex',
                9: 'Patient Alias',
                10: 'Race',
                11: 'Patient Address',
                12: 'County Code',
                13: 'Phone Number - Home',
                14: 'Phone Number - Business'
            },
            'OBR': {
                1: 'Set ID',
                2: 'Placer Order Number',
                3: 'Filler Order Number',
                4: 'Universal Service Identifier',
                5: 'Priority',
                6: 'Requested Date/Time',
                7: 'Observation Date/Time',
                8: 'Observation End Date/Time',
                9: 'Collection Volume',
                10: 'Collector Identifier'
            },
            'OBX': {
                1: 'Set ID',
                2: 'Value Type',
                3: 'Observation Identifier',
                4: 'Observation Sub-ID',
                5: 'Observation Value',
                6: 'Units',
                7: 'References Range',
                8: 'Abnormal Flags',
                9: 'Probability',
                10: 'Nature of Abnormal Test'            }
        }
        
        segment_fields = field_descriptions.get(segment_type, {})
        return segment_fields.get(field_number, f'Field {field_number}')
    
    def validate_message(self, message_text: str) -> List[str]:
        """Validate HL7 message and return list of errors"""
        errors = []
        warnings = []
        
        if not message_text.strip():
            errors.append("Message is empty")
            return errors
        
        # Normalize line endings
        normalized_text = message_text.replace('\r\n', '\r').replace('\n', '\r')
        
        # Check for MSH segment
        if not normalized_text.startswith('MSH'):
            errors.append("Message must start with MSH segment")
            return errors
        
        # Check for minimum MSH fields
        if len(normalized_text) < 8:
            errors.append("MSH segment is too short (minimum 8 characters required)")
            return errors
        
        # Extract encoding characters from MSH
        try:
            field_sep = normalized_text[3]
            encoding_chars = normalized_text[4:8]
        except IndexError:
            errors.append("Cannot extract encoding characters from MSH segment")
            return errors
        
        # Check for proper field separators
        segments = normalized_text.split('\r')
        segments = [seg.strip() for seg in segments if seg.strip()]
        
        for i, segment in enumerate(segments):
            segment_num = i + 1
            
            # Check minimum segment length
            if len(segment) < 3:
                errors.append(f"Segment {segment_num} is too short (minimum 3 characters)")
                continue
              # Extract segment type
            segment_type = segment[:3]
            
            # Check if segment type is alphanumeric (allows PD1, PV1, IN1, etc.)
            if not segment_type.isalnum():
                errors.append(f"Segment {segment_num} has invalid segment type '{segment_type}' (must be 3 alphanumeric characters)")
                continue
            
            # Segment type should be uppercase
            if not segment_type.isupper():
                errors.append(f"Segment {segment_num} has invalid segment type '{segment_type}' (must be uppercase)")
                continue
            
            # Check if this is a known segment type
            if segment_type not in self.segment_descriptions:
                # Only warn for unknown segments, don't error (allows Z-segments and custom segments)
                warnings.append(f"Segment {segment_num} type '{segment_type}' is not a standard HL7 segment")
            
            # For non-MSH segments, check for field separator
            if segment_num > 1 and len(segment) > 3:
                if segment[3] != field_sep:
                    errors.append(f"Segment {segment_num} ({segment_type}) missing field separator after segment ID")
        
        # Combine errors and warnings (warnings won't trigger red highlighting)
        return errors
