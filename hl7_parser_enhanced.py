import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
                             QWidget, QTreeWidget, QTreeWidgetItem, QTextEdit, 
                             QPushButton, QLabel, QSplitter, QMessageBox, QFileDialog,
                             QStatusBar, QMenuBar, QAction, QTabWidget, QTextBrowser)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QIcon, QPixmap, QColor, QBrush, QTextCursor
from hl7_parser_core import HL7MessageParser


class EnhancedHL7TreeWidget(QTreeWidget):
    """Enhanced tree widget with additional features"""
    
    def __init__(self, parent_window=None):
        super().__init__()
        self.parent_window = parent_window
        self.setHeaderLabels(['Element', 'Value', 'Position', 'Type', 'Length'])
        self.setColumnWidth(0, 250)
        self.setColumnWidth(1, 300)
        self.setColumnWidth(2, 100)
        self.setColumnWidth(3, 100)
        self.setColumnWidth(4, 80)
        
        # Enable selection and interaction
        self.itemClicked.connect(self.on_item_clicked)
        self.itemExpanded.connect(self.on_item_expanded)
          # Style the tree        self.setAlternatingRowColors(True)
        self.setRootIsDecorated(True)
        
        # Store error items for highlighting
        self.error_items = []
    
    def clear_error_highlights(self):
        """Clear all error highlights from the tree"""
        # First check if items still exist before trying to modify them
        valid_items = []
        for item in self.error_items:
            try:
                # Try to access the item - if it's been deleted, this will raise RuntimeError
                _ = item.text(0)
                for col in range(self.columnCount()):
                    item.setBackground(col, QBrush(Qt.white))
                    item.setForeground(col, QBrush(Qt.black))
                valid_items.append(item)
            except RuntimeError:
                # Item has been deleted, skip it
                pass
        self.error_items = valid_items
    
    def highlight_error_item(self, item):
        """Highlight an item in red to indicate an error"""
        error_color = QColor(255, 200, 200)  # Light red background
        text_color = QColor(139, 0, 0)  # Dark red text
        
        for col in range(self.columnCount()):
            item.setBackground(col, QBrush(error_color))
            item.setForeground(col, QBrush(text_color))
        
        self.error_items.append(item)
    
    def on_item_clicked(self, item, column):
        """Handle item click to show details and highlight text"""
        if self.parent_window:
            # Get position from the tree item
            position_text = item.text(2)  # Position column
            if position_text and position_text != "N/A":
                try:
                    # Parse position (format: "start-end")
                    parts = position_text.split('-')
                    if len(parts) == 2:
                        start_pos = int(parts[0])
                        end_pos = int(parts[1])
                        
                        # Highlight the text in the input area
                        self.parent_window.highlight_text_range(start_pos, end_pos)
                except (ValueError, IndexError):
                    pass  # Invalid position format
    
    def on_item_expanded(self, item):
        """Handle item expansion"""
        # Resize columns when items are expanded
        self.resizeColumnToContents(0)


class HL7ParserMainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.parser = HL7MessageParser()
        self.current_file_path = None
        self.init_ui()
        self.setup_sample_messages()
    
    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle('HL7 Message Parser & Tree Viewer v1.0')
        self.setGeometry(100, 100, 1400, 900)
        
        # Create menu bar
        self.create_menu_bar()
        
        # Create status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage('Ready to parse HL7 messages')
        
        # Central widget with tabs
        self.central_widget = QTabWidget()
        self.setCentralWidget(self.central_widget)
        
        # Main parser tab
        self.create_main_tab()
        
        # Help tab
        self.create_help_tab()
    
    def create_menu_bar(self):
        """Create application menu bar"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu('File')
        
        open_action = QAction('Open HL7 File', self)
        open_action.setShortcut('Ctrl+O')
        open_action.triggered.connect(self.load_file)
        file_menu.addAction(open_action)
        
        save_action = QAction('Save Parsed Output', self)
        save_action.setShortcut('Ctrl+S')
        save_action.triggered.connect(self.save_output)
        file_menu.addAction(save_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction('Exit', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Edit menu
        edit_menu = menubar.addMenu('Edit')
        
        clear_action = QAction('Clear All', self)
        clear_action.setShortcut('Ctrl+L')
        clear_action.triggered.connect(self.clear_all)
        edit_menu.addAction(clear_action)
          # Tools menu
        tools_menu = menubar.addMenu('Tools')
        
        validate_action = QAction('Validate Message', self)
        validate_action.setShortcut('Ctrl+V')
        validate_action.triggered.connect(self.validate_message)
        tools_menu.addAction(validate_action)
        
        # Help menu
        help_menu = menubar.addMenu('Help')        
        about_action = QAction('About', self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def create_main_tab(self):
        """Create the main parsing tab"""
        main_widget = QWidget()
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(5, 5, 5, 5)  # Reduce margins
        main_layout.setSpacing(5)  # Reduce spacing between elements
        
        # Toolbar (title removed to save space)
        toolbar_layout = QHBoxLayout()
        
        self.load_button = QPushButton('📁 Load HL7 File')
        self.load_button.setToolTip('Load HL7 message from file')
        self.load_button.clicked.connect(self.load_file)
        toolbar_layout.addWidget(self.load_button)
        
        self.parse_button = QPushButton('🔍 Parse Message')
        self.parse_button.setToolTip('Parse the HL7 message and show structure')
        self.parse_button.clicked.connect(self.parse_message)
        toolbar_layout.addWidget(self.parse_button)
        
        self.validate_button = QPushButton('✓ Validate')
        self.validate_button.setToolTip('Validate HL7 message format')
        self.validate_button.clicked.connect(self.validate_message)
        toolbar_layout.addWidget(self.validate_button)
        
        self.clear_button = QPushButton('🗑️ Clear')
        self.clear_button.setToolTip('Clear all content')
        self.clear_button.clicked.connect(self.clear_all)
        toolbar_layout.addWidget(self.clear_button)
        
        self.sample_button = QPushButton('📋 Load Sample')
        self.sample_button.setToolTip('Load sample HL7 message')
        self.sample_button.clicked.connect(self.load_sample_message)
        toolbar_layout.addWidget(self.sample_button)
        
        toolbar_layout.addStretch()
        main_layout.addLayout(toolbar_layout)
        
        # Main content area
        splitter = QSplitter(Qt.Horizontal)
          # Left side - Input area
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(3)
        
        input_label = QLabel('HL7 Message Input:')
        input_label.setFont(QFont('Arial', 10, QFont.Bold))
        left_layout.addWidget(input_label)
        
        self.input_text = QTextEdit()
        self.input_text.setFont(QFont('Consolas', 10))
        self.input_text.setPlaceholderText('Paste your HL7 message here or click "Load Sample" to get started...')
        self.input_text.textChanged.connect(self.on_text_changed)
        left_layout.addWidget(self.input_text)        
        # Character count label
        self.char_count_label = QLabel('Characters: 0')
        self.char_count_label.setFont(QFont('Arial', 9))
        self.char_count_label.setStyleSheet("QLabel { color: #666; }")
        left_layout.addWidget(self.char_count_label)
        
        # Right side - Tree view
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(3)
        
        tree_label = QLabel('Parsed HL7 Structure:')
        tree_label.setFont(QFont('Arial', 10, QFont.Bold))
        right_layout.addWidget(tree_label)
        
        self.tree_widget = EnhancedHL7TreeWidget(parent_window=self)
        right_layout.addWidget(self.tree_widget)
        
        # Tree statistics
        self.tree_stats_label = QLabel('Segments: 0, Fields: 0, Components: 0')
        self.tree_stats_label.setFont(QFont('Arial', 9))
        self.tree_stats_label.setStyleSheet("QLabel { color: #666; }")
        right_layout.addWidget(self.tree_stats_label)
        
        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setSizes([500, 900])
        
        main_layout.addWidget(splitter)
        
        self.central_widget.addTab(main_widget, "HL7 Parser")
    
    def create_help_tab(self):
        """Create the help tab"""
        help_widget = QWidget()
        help_layout = QVBoxLayout(help_widget)
        
        help_browser = QTextBrowser()
        help_content = """
        <h2>HL7 Message Parser - Help</h2>
        
        <h3>Overview</h3>
        <p>This application parses HL7 (Health Level 7) messages and displays them in a hierarchical tree structure 
        with detailed position information for each element.</p>
        
        <h3>Features</h3>
        <ul>
            <li><b>Message Parsing:</b> Parse standard HL7 v2.x messages</li>
            <li><b>Tree Visualization:</b> Interactive tree view of message structure</li>
            <li><b>Position Tracking:</b> Exact character positions for all elements</li>
            <li><b>Validation:</b> Check HL7 message format and structure</li>
            <li><b>File Support:</b> Load and save HL7 messages</li>
        </ul>
        
        <h3>How to Use</h3>
        <ol>
            <li><b>Load Message:</b> Paste HL7 text or load from file</li>
            <li><b>Parse:</b> Click "Parse Message" to analyze structure</li>
            <li><b>Explore:</b> Expand/collapse tree nodes to explore</li>
            <li><b>Validate:</b> Use "Validate" to check message format</li>
        </ol>
        
        <h3>Tree Structure</h3>
        <p>The parsed message shows:</p>
        <ul>
            <li><b>Segments:</b> MSH, PID, OBR, OBX, etc.</li>
            <li><b>Fields:</b> Individual data fields within segments</li>
            <li><b>Components:</b> Sub-components separated by ^ (caret)</li>
            <li><b>Position:</b> Character range in original message</li>
        </ul>
        
        <h3>Supported Segments</h3>
        <table border="1" cellpadding="5">
            <tr><th>Segment</th><th>Description</th></tr>
            <tr><td>MSH</td><td>Message Header</td></tr>
            <tr><td>PID</td><td>Patient Identification</td></tr>
            <tr><td>PV1</td><td>Patient Visit</td></tr>
            <tr><td>OBR</td><td>Observation Request</td></tr>
            <tr><td>OBX</td><td>Observation Result</td></tr>
            <tr><td>NK1</td><td>Next of Kin</td></tr>
            <tr><td>AL1</td><td>Patient Allergy Information</td></tr>
        </table>
        
        <h3>Keyboard Shortcuts</h3>
        <ul>
            <li><b>Ctrl+O:</b> Open file</li>
            <li><b>Ctrl+S:</b> Save output</li>
            <li><b>Ctrl+L:</b> Clear all</li>
            <li><b>Ctrl+V:</b> Validate message</li>
            <li><b>Ctrl+Q:</b> Exit application</li>
        </ul>
        """
        
        help_browser.setHtml(help_content)
        help_layout.addWidget(help_browser)
        
        self.central_widget.addTab(help_widget, "Help")
    
    def setup_sample_messages(self):
        """Setup sample HL7 messages"""
        self.sample_messages = {
            "ORU^R01 (Lab Result)": """MSH|^~\\&|GHH LAB|ELAB-3|GHH OE|BLDG4|200202150930||ORU^R01|CNTRL-3456|P|2.4
PID|||PATID1234^5^M11^ADT1^MR^UNIVERSITY HOSPITAL~123456789^^^USSSA^SS||EVERYMAN^ADAM^A^III||19610615|M||C|1200 N ELM STREET^^GREENSBORO^NC^27401-1020|GL|(919)379-1212|(919)271-3434||S||PATID12345001^2^M10^ADT1^AN^A|123456789|9-87654^NC
OBR|1|845439^GHH OE|1045813^GHH LAB|1554-5^GLUCOSE^LN|||200202150730|||||||||ORDERING^PHYSICIAN^^^^||||||||F|||||||||||
OBX|1|SN|1554-5^GLUCOSE^LN|^182|mg/dl|70_105|H|||F""",
            
            "ADT^A04 (Patient Registration)": """MSH|^~\\&|SENDING_APPLICATION|SENDING_FACILITY|RECEIVING_APPLICATION|RECEIVING_FACILITY|20080115153000||ADT^A04^ADT_A01|0123456789|P|2.5
EVN||200801151530|||^KOWALSKI^ROBERT^^^^^^^^^^^^UPIN
PID|1||PATID1234^5^M11^ADT1^MR^UNIVERSITY HOSPITAL~123456789^^^USSSA^SS||EVERYMAN^ADAM^A^III||19610615|M||C|1200 N ELM STREET^^GREENSBORO^NC^27401-1020|GL|(919)379-1212|(919)271-3434||S||PATID12345001^2^M10^ADT1^AN^A|123456789|9-87654^NC
NK1|1|EVERYMAN^BARBARA^J|02|N/A
PV1|1|I|2000^2012^01||||004777^ATTEND^AARON^A|||SUR|||19|1|A0||19|1|||||||||||||||||||||||||200801151530|200801151530|1"""
        }
    
    def load_sample_message(self):
        """Load a sample HL7 message"""
        # For now, load the first sample message
        sample_name = list(self.sample_messages.keys())[0]
        sample_message = self.sample_messages[sample_name]
        self.input_text.setPlainText(sample_message)
        self.status_bar.showMessage(f'Loaded sample: {sample_name}')
    
    def on_text_changed(self):
        """Handle text change in input area"""
        text = self.input_text.toPlainText()
        char_count = len(text)
        line_count = text.count('\n') + 1 if text else 0
        self.char_count_label.setText(f'Characters: {char_count}, Lines: {line_count}')
    
    def highlight_text_range(self, start_pos, end_pos):
        """Highlight a specific text range in the input area"""
        cursor = self.input_text.textCursor()
        
        # Move cursor to start position
        cursor.setPosition(start_pos)
        # Select to end position
        cursor.setPosition(end_pos, QTextCursor.KeepAnchor)
        
        # Set the cursor (this will highlight the selection)
        self.input_text.setTextCursor(cursor)
        
        # Ensure the selection is visible
        self.input_text.ensureCursorVisible()
        
        # Optional: Set focus to the text edit so highlighting is more visible
        self.input_text.setFocus()
    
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
                    self.current_file_path = file_path
                    self.status_bar.showMessage(f'Loaded: {file_path}')
            except Exception as e:
                QMessageBox.critical(self, 'Error', f'Failed to load file: {str(e)}')
    
    def save_output(self):
        """Save parsed output to file"""
        if not self.tree_widget.topLevelItemCount():
            QMessageBox.warning(self, 'Warning', 'No parsed data to save.')
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            'Save Parsed Output',
            '',
            'Text Files (*.txt);;All Files (*)'
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as file:
                    output = self._generate_tree_output()
                    file.write(output)
                    self.status_bar.showMessage(f'Saved: {file_path}')
            except Exception as e:
                QMessageBox.critical(self, 'Error', f'Failed to save file: {str(e)}')
    
    def _generate_tree_output(self):
        """Generate text output of parsed tree"""
        output = "HL7 Message Parse Results\n"
        output += "=" * 50 + "\n\n"
        
        def traverse_item(item, level=0):
            indent = "  " * level
            name = item.text(0)
            value = item.text(1)
            position = item.text(2)
            item_type = item.text(3)
            
            result = f"{indent}{name}\n"
            result += f"{indent}  Value: {value}\n"
            result += f"{indent}  Position: {position}\n"
            result += f"{indent}  Type: {item_type}\n\n"
            
            for i in range(item.childCount()):
                result += traverse_item(item.child(i), level + 1)
            
            return result
        
        for i in range(self.tree_widget.topLevelItemCount()):
            output += traverse_item(self.tree_widget.topLevelItem(i))        
        return output
    
    def parse_message(self):
        """Parse the HL7 message and populate tree widget"""
        message_text = self.input_text.toPlainText().strip()        
        if not message_text:
            QMessageBox.warning(self, 'Warning', 'Please enter an HL7 message to parse.')
            return
        
        try:
            # Parse message
            tree_data = self.parser.parse_message(message_text)
            
            # Clear existing tree and error highlights
            self.tree_widget.clear()
            self.tree_widget.error_items.clear()  # Clear error items list
            
            # Populate tree widget
            self.populate_tree(tree_data)
            
            # Update statistics
            self.update_tree_statistics()
            
            self.status_bar.showMessage('HL7 message parsed successfully')
            
        except Exception as e:
            QMessageBox.critical(self, 'Parse Error', str(e))
            self.status_bar.showMessage('Parse failed')
    
    def validate_message(self):
        """Validate HL7 message format"""
        message_text = self.input_text.toPlainText().strip()
        
        if not message_text:
            QMessageBox.warning(self, 'Warning', 'Please enter an HL7 message to validate.')
            return
        
        # Clear previous error highlights
        self.tree_widget.clear_error_highlights()
        
        try:
            errors = self.parser.validate_message(message_text)
            
            if not errors:
                QMessageBox.information(self, 'Validation Result', 'HL7 message is valid!')
                self.status_bar.showMessage('Message validation passed')
            else:
                # Highlight errors in tree
                self.highlight_validation_errors(errors)
                
                error_text = '\n'.join([f"• {error}" for error in errors])
                QMessageBox.warning(self, 'Validation Errors', f'Found {len(errors)} error(s):\n\n{error_text}')
                self.status_bar.showMessage(f'Validation failed: {len(errors)} error(s)')
                
        except Exception as e:
            QMessageBox.critical(self, 'Validation Error', f'Failed to validate message: {str(e)}')
    
    def highlight_validation_errors(self, errors):
        """Highlight tree nodes that have validation errors"""
        # Parse error messages to identify which segments have errors
        for error in errors:
            error_lower = error.lower()
            
            # Check for segment-specific errors
            if 'segment' in error_lower:
                # Extract segment number if present
                import re
                match = re.search(r'segment (\d+)', error_lower)
                if match:
                    segment_num = int(match.group(1)) - 1  # 0-indexed
                    if segment_num < self.tree_widget.topLevelItemCount():
                        item = self.tree_widget.topLevelItem(segment_num)
                        self.tree_widget.highlight_error_item(item)
                        item.setExpanded(True)  # Expand to show the error
            
            # Highlight MSH segment if it's mentioned
            elif 'msh' in error_lower or 'message must start' in error_lower:
                if self.tree_widget.topLevelItemCount() > 0:
                    item = self.tree_widget.topLevelItem(0)
                    self.tree_widget.highlight_error_item(item)
                    item.setExpanded(True)
            
            # If message is empty or too short, highlight all
            elif 'empty' in error_lower or 'too short' in error_lower:
                for i in range(self.tree_widget.topLevelItemCount()):
                    item = self.tree_widget.topLevelItem(i)
                    self.tree_widget.highlight_error_item(item)
    
    def populate_tree(self, tree_data):
        """Populate the tree widget with parsed data"""
        for item_data in tree_data:
            self.add_tree_item(self.tree_widget, item_data)
        
        # Expand first level
        for i in range(self.tree_widget.topLevelItemCount()):
            self.tree_widget.topLevelItem(i).setExpanded(True)
    
    def add_tree_item(self, parent, item_data):
        """Add an item to the tree widget"""
        item = QTreeWidgetItem(parent)
        item.setText(0, item_data['name'])
        item.setText(1, item_data['value'][:100] + ('...' if len(item_data['value']) > 100 else ''))  # Truncate long values
        item.setText(2, item_data['position'])
        item.setText(3, item_data['type'])
        item.setText(4, str(len(item_data['value'])))  # Length column
        
        # Add tooltip with full value
        item.setToolTip(1, item_data['value'])
        
        # Add children recursively
        for child_data in item_data.get('children', []):
            self.add_tree_item(item, child_data)
        
        return item
    
    def update_tree_statistics(self):
        """Update tree statistics display"""
        segment_count = 0
        field_count = 0
        component_count = 0
        
        def count_items(item):
            nonlocal segment_count, field_count, component_count
            item_type = item.text(3)
            
            if item_type == 'Segment':
                segment_count += 1
            elif item_type == 'Field':
                field_count += 1
            elif item_type == 'Component':
                component_count += 1
            
            for i in range(item.childCount()):
                count_items(item.child(i))        
        for i in range(self.tree_widget.topLevelItemCount()):
            count_items(self.tree_widget.topLevelItem(i))
        
        self.tree_stats_label.setText(f'Segments: {segment_count}, Fields: {field_count}, Components: {component_count}')    
    def clear_all(self):
        """Clear input and tree widget"""
        self.input_text.clear()
        self.tree_widget.clear()
        self.tree_widget.error_items.clear()  # Clear error items list
        self.tree_stats_label.setText('Segments: 0, Fields: 0, Components: 0')
        self.current_file_path = None
        self.status_bar.showMessage('Cleared')
    
    def show_about(self):
        """Show about dialog"""
        about_text = """
        <h3>HL7 Message Parser v1.0</h3>
        <p>A professional HL7 message parser and tree visualizer.</p>
        <p><b>Features:</b></p>
        <ul>
            <li>Parse HL7 v2.x messages</li>
            <li>Interactive tree visualization</li>
            <li>Position tracking</li>
            <li>Message validation</li>
            <li>File import/export</li>
        </ul>
        <p><b>Built with:</b> Python, PyQt5</p>
        <p><b>Author:</b> Justin Romaine - Titanium Solutions</p>
        """
        
        QMessageBox.about(self, 'About HL7 Parser', about_text)


def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    
    # Set application properties
    app.setApplicationName('HL7 Parser')
    app.setApplicationVersion('1.0')
    app.setOrganizationName('HL7 Tools')
    
    # Apply application style
    app.setStyle('Fusion')
    
    # Create and show main window
    window = HL7ParserMainWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
