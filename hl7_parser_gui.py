import sys
import hl7
from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
                             QWidget, QTreeWidget, QTreeWidgetItem, QTextEdit, 
                             QPushButton, QLabel, QSplitter, QMessageBox, QFileDialog)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QIcon


class HL7TreeWidget(QTreeWidget):
    def __init__(self):
        super().__init__()
        self.setHeaderLabels(['Element', 'Value', 'Position', 'Type'])
        self.setColumnWidth(0, 200)
        self.setColumnWidth(1, 300)
        self.setColumnWidth(2, 100)
        self.setColumnWidth(3, 100)
        
        # Enable selection of items
        self.itemClicked.connect(self.on_item_clicked)
    
    def on_item_clicked(self, item, column):
        """Handle item click to show details"""
        pass


class HL7Parser:
    def __init__(self):
        self.field_separator = '|'
        self.component_separator = '^'
        self.repetition_separator = '~'
        self.escape_character = '\\'
        self.subcomponent_separator = '&'
    
    def parse_message(self, message_text):
        """Parse HL7 message and return structured data with positions"""
        try:
            # Parse with python-hl7
            message = hl7.parse(message_text)
            return self._build_tree_data(message, message_text)
        except Exception as e:
            raise Exception(f"Failed to parse HL7 message: {str(e)}")
    
    def _build_tree_data(self, message, original_text):
        """Build tree data structure with position information"""
        tree_data = []
        current_pos = 0
        
        for segment_idx, segment in enumerate(message):
            segment_name = str(segment[0])
            segment_start = original_text.find(segment_name, current_pos)
            segment_end = original_text.find('\r', segment_start)
            if segment_end == -1:
                segment_end = len(original_text)
            
            segment_data = {
                'name': f"Segment {segment_idx + 1}: {segment_name}",
                'value': str(segment).replace('\r', ''),
                'position': f"{segment_start}-{segment_end}",
                'type': 'Segment',
                'children': []
            }
            
            # Parse fields within segment
            for field_idx, field in enumerate(segment):
                if field_idx == 0:  # Skip segment ID
                    continue
                
                field_name = f"Field {field_idx}"
                field_value = str(field) if field else ""
                
                field_data = {
                    'name': field_name,
                    'value': field_value,
                    'position': self._find_field_position(original_text, segment_start, field_idx, field_value),
                    'type': 'Field',
                    'children': []
                }
                
                # Parse components if field contains component separator
                if field_value and self.component_separator in field_value:
                    components = field_value.split(self.component_separator)
                    for comp_idx, component in enumerate(components):
                        if component:
                            comp_data = {
                                'name': f"Component {comp_idx + 1}",
                                'value': component,
                                'position': self._find_component_position(field_value, comp_idx, component),
                                'type': 'Component',
                                'children': []
                            }
                            field_data['children'].append(comp_data)
                
                segment_data['children'].append(field_data)
            
            tree_data.append(segment_data)
            current_pos = segment_end
        
        return tree_data
    
    def _find_field_position(self, text, segment_start, field_idx, field_value):
        """Find the position of a field within the message"""
        if not field_value:
            return "N/A"
        
        # Simple position calculation - could be enhanced
        field_start = text.find(field_value, segment_start)
        if field_start != -1:
            return f"{field_start}-{field_start + len(field_value)}"
        return "N/A"
    
    def _find_component_position(self, field_value, comp_idx, component):
        """Find the position of a component within a field"""
        if not component:
            return "N/A"
        
        comp_start = field_value.find(component)
        if comp_start != -1:
            return f"{comp_start}-{comp_start + len(component)}"
        return "N/A"


class HL7ParserGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.parser = HL7Parser()
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle('HL7 Message Parser')
        self.setGeometry(100, 100, 1200, 800)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout(central_widget)
        
        # Title
        title_label = QLabel('HL7 Message Parser & Tree Viewer')
        title_label.setFont(QFont('Arial', 14, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)
        
        # Button layout
        button_layout = QHBoxLayout()
        
        self.load_button = QPushButton('Load HL7 File')
        self.load_button.clicked.connect(self.load_file)
        button_layout.addWidget(self.load_button)
        
        self.parse_button = QPushButton('Parse Message')
        self.parse_button.clicked.connect(self.parse_message)
        button_layout.addWidget(self.parse_button)
        
        self.clear_button = QPushButton('Clear')
        self.clear_button.clicked.connect(self.clear_all)
        button_layout.addWidget(self.clear_button)
        
        button_layout.addStretch()
        main_layout.addLayout(button_layout)
        
        # Splitter for input and tree view
        splitter = QSplitter(Qt.Horizontal)
        
        # Left side - Input
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        
        input_label = QLabel('HL7 Message Input:')
        input_label.setFont(QFont('Arial', 10, QFont.Bold))
        left_layout.addWidget(input_label)
        
        self.input_text = QTextEdit()
        self.input_text.setFont(QFont('Consolas', 9))
        self.input_text.setPlaceholderText('Paste your HL7 message here...')
        left_layout.addWidget(self.input_text)
        
        # Right side - Tree view
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        
        tree_label = QLabel('Parsed HL7 Structure:')
        tree_label.setFont(QFont('Arial', 10, QFont.Bold))
        right_layout.addWidget(tree_label)
        
        self.tree_widget = HL7TreeWidget()
        right_layout.addWidget(self.tree_widget)
        
        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setSizes([400, 800])
        
        main_layout.addWidget(splitter)
        
        # Status bar
        self.statusBar().showMessage('Ready to parse HL7 messages')
        
        # Add sample message
        self.add_sample_message()
    
    def add_sample_message(self):
        """Add a sample HL7 message for testing"""
        sample_message = """MSH|^~\\&|GHH LAB|ELAB-3|GHH OE|BLDG4|200202150930||ORU^R01|CNTRL-3456|P|2.4
PID|||PATID1234^5^M11^ADT1^MR^UNIVERSITY HOSPITAL~123456789^^^USSSA^SS||EVERYMAN^ADAM^A^III||19610615|M||C|1200 N ELM STREET^^GREENSBORO^NC^27401-1020|GL|(919)379-1212|(919)271-3434||S||PATID12345001^2^M10^ADT1^AN^A|123456789|9-87654^NC
OBR|1|845439^GHH OE|1045813^GHH LAB|1554-5^GLUCOSE^LN|||200202150730|||||||||ORDERING^PHYSICIAN^^^^||||||||F|||||||||||
OBX|1|SN|1554-5^GLUCOSE^LN|^182|mg/dl|70_105|H|||F"""
        
        self.input_text.setPlainText(sample_message)
    
    def load_file(self):
        """Load HL7 message from file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, 
            'Open HL7 File', 
            '', 
            'HL7 Files (*.hl7 *.txt);;All Files (*)'
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    content = file.read()
                    self.input_text.setPlainText(content)
                    self.statusBar().showMessage(f'Loaded file: {file_path}')
            except Exception as e:
                QMessageBox.critical(self, 'Error', f'Failed to load file: {str(e)}')
    
    def parse_message(self):
        """Parse the HL7 message and populate tree widget"""
        message_text = self.input_text.toPlainText().strip()
        
        if not message_text:
            QMessageBox.warning(self, 'Warning', 'Please enter an HL7 message to parse.')
            return
        
        try:
            # Parse message
            tree_data = self.parser.parse_message(message_text)
            
            # Clear existing tree
            self.tree_widget.clear()
            
            # Populate tree widget
            self.populate_tree(tree_data)
            
            self.statusBar().showMessage('HL7 message parsed successfully')
            
        except Exception as e:
            QMessageBox.critical(self, 'Parse Error', str(e))
            self.statusBar().showMessage('Parse failed')
    
    def populate_tree(self, tree_data):
        """Populate the tree widget with parsed data"""
        for item_data in tree_data:
            self.add_tree_item(self.tree_widget, item_data)
        
        # Expand all items
        self.tree_widget.expandAll()
    
    def add_tree_item(self, parent, item_data):
        """Add an item to the tree widget"""
        item = QTreeWidgetItem(parent)
        item.setText(0, item_data['name'])
        item.setText(1, item_data['value'])
        item.setText(2, item_data['position'])
        item.setText(3, item_data['type'])
        
        # Add children recursively
        for child_data in item_data.get('children', []):
            self.add_tree_item(item, child_data)
        
        return item
    
    def clear_all(self):
        """Clear input and tree widget"""
        self.input_text.clear()
        self.tree_widget.clear()
        self.statusBar().showMessage('Cleared')


def main():
    app = QApplication(sys.argv)
    
    # Set application properties
    app.setApplicationName('HL7 Parser')
    app.setApplicationVersion('1.0')
    
    # Create and show main window
    window = HL7ParserGUI()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
