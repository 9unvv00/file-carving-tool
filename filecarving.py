import sys
import os
import time
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QPushButton, QTextEdit, QFileDialog, QLabel, 
                             QMessageBox, QProgressBar, QGroupBox)
from PyQt6.QtCore import QThread, pyqtSignal, Qt
from PyQt6.QtGui import QFont, QPalette, QColor

# -------------------------------------------------------------------------
# [Core Logic] 파일 카빙 스레드 (기능 복구됨)
# -------------------------------------------------------------------------
class CarvingThread(QThread):
    log_signal = pyqtSignal(str)       
    progress_signal = pyqtSignal(int)  
    finished_signal = pyqtSignal()     

    def __init__(self, file_path):
        super().__init__()
        self.file_path = file_path
        
        # 지원할 파일 시그니처 DB
        self.signatures = [
            {
                "type": "JPG",
                "ext": ".jpg",
                "header": b'\xFF\xD8',            
                "footer": b'\xFF\xD9',            
                "footer_offset": 2                
            },
            {
                "type": "PNG",
                "ext": ".png",
                "header": b'\x89\x50\x4E\x47\x0D\x0A\x1A\x0A', 
                "footer": b'\x49\x45\x4E\x44\xAE\x42\x60\x82', 
                "footer_offset": 8                
            },
            {
                "type": "GIF",
                "ext": ".gif",
                "header": b'\x47\x49\x46\x38',    
                "footer": b'\x00\x3B',            
                "footer_offset": 2
            }
        ]

    def run(self):
        try:
            self.log_signal.emit(f"[SYSTEM] Analysis started on: {self.file_path}")
            
            with open(self.file_path, 'rb') as f:
                data = f.read()

            total_size = len(data)
            self.log_signal.emit(f"[INFO] File loaded. Size: {total_size} bytes")
            self.log_signal.emit(f"[INFO] Signature scanning in progress...")
            
            cursor = 0   
            count = 0    
            
            output_dir = "recovered_files"
            if not os.path.exists(output_dir):
                os.makedirs(output_dir)

            while cursor < total_size:
                nearest_header_idx = -1
                detected_sig = None

                for sig in self.signatures:
                    idx = data.find(sig['header'], cursor)
                    if idx != -1:
                        if nearest_header_idx == -1 or idx < nearest_header_idx:
                            nearest_header_idx = idx
                            detected_sig = sig

                if nearest_header_idx == -1:
                    break

                start_pos = nearest_header_idx
                footer_search_start = start_pos + len(detected_sig['header'])
                footer_pos = data.find(detected_sig['footer'], footer_search_start)

                if footer_pos != -1:
                    end_pos = footer_pos + detected_sig['footer_offset']
                    file_data = data[start_pos:end_pos]
                    file_size = len(file_data)

                    if file_size > 50:
                        count += 1
                        file_name = f"recovered_{count}{detected_sig['ext']}"
                        save_path = os.path.join(output_dir, file_name)
                        
                        with open(save_path, 'wb') as rf:
                            rf.write(file_data)
                        
                        self.log_signal.emit(f"[RECOVERED] {file_name} | Type: {detected_sig['type']} | Size: {file_size} bytes")
                        cursor = end_pos
                    else:
                        cursor = start_pos + 1
                else:
                    self.log_signal.emit(f"[WARNING] Header found at {hex(start_pos)} but no Footer. Skipping.")
                    cursor = start_pos + 1

                progress = int((cursor / total_size) * 100)
                self.progress_signal.emit(progress)

            self.progress_signal.emit(100)
            self.log_signal.emit("-" * 50)
            self.log_signal.emit(f"[COMPLETE] Total {count} files recovered.")
            self.finished_signal.emit()

        except Exception as e:
            self.log_signal.emit(f"[ERROR] {str(e)}")
            import traceback
            self.log_signal.emit(traceback.format_exc())

# -------------------------------------------------------------------------
# [GUI] 사용자 인터페이스 (스타일 수정 + 기능 복구)
# -------------------------------------------------------------------------
class ForensicToolGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        self.setWindowTitle('Digital Forensic File Carver v1.0')
        self.setGeometry(300, 300, 800, 600)
        
        # [스타일] 알림창 글씨 하얗게 + 다크 테마 적용
        self.setStyleSheet("""
            QMainWindow { background-color: #2b2b2b; }
            QLabel { color: #ffffff; font-size: 14px; }
            QPushButton { 
                background-color: #007acc; color: white; font-weight: bold; 
                border-radius: 5px; padding: 10px; font-size: 14px;
            }
            QPushButton:hover { background-color: #005f9e; }
            QPushButton:disabled { background-color: #555555; color: #aaaaaa; }
            QTextEdit { 
                background-color: #1e1e1e; color: #00ff00; 
                font-family: 'Consolas', 'Courier New'; font-size: 12px; border: 1px solid #444;
            }
            QProgressBar {
                border: 2px solid grey; border-radius: 5px; text-align: center; color: black;
            }
            QProgressBar::chunk { background-color: #007acc; width: 20px; }
            QGroupBox { color: white; font-weight: bold; margin-top: 10px; }
            
            /* 알림창(팝업) 스타일 */
            QMessageBox {
                background-color: #2b2b2b;
                color: #ffffff;
            }
            QMessageBox QLabel {
                color: #ffffff; 
                font-size: 14px;
            }
            QMessageBox QPushButton {
                background-color: #007acc;
                color: white;
                border-radius: 3px;
                padding: 6px 12px;
                font-size: 12px;
            }
        """)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        title_label = QLabel("Forensic File Recovery Tool")
        title_label.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title_label)

        desc_label = QLabel("Supports: JPG, PNG, GIF extraction from raw binary/dump files.")
        desc_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc_label.setStyleSheet("color: #aaaaaa; font-size: 12px;")
        main_layout.addWidget(desc_label)

        control_group = QGroupBox("Control Panel")
        control_layout = QVBoxLayout()
        
        self.btn_load = QPushButton("Load Image & Start Carving")
        self.btn_load.clicked.connect(self.start_process) # 기능 연결 확인!
        control_layout.addWidget(self.btn_load)
        
        control_group.setLayout(control_layout)
        main_layout.addWidget(control_group)

        log_group = QGroupBox("Analysis Log")
        log_layout = QVBoxLayout()
        
        self.txt_log = QTextEdit()
        self.txt_log.setReadOnly(True)
        log_layout.addWidget(self.txt_log)
        
        log_group.setLayout(log_layout)
        main_layout.addWidget(log_group)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        main_layout.addWidget(self.progress_bar)

        footer_label = QLabel("Developed for Forensic Seminar Project")
        footer_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        footer_label.setStyleSheet("color: #555555; font-size: 10px;")
        main_layout.addWidget(footer_label)

        central_widget.setLayout(main_layout)

    # [중요] 기능 함수들 다시 복구됨!
    def start_process(self):
        fname, _ = QFileDialog.getOpenFileName(self, 'Select Raw Image or File')
        
        if fname:
            self.btn_load.setEnabled(False)
            self.btn_load.setText("Processing...")
            self.txt_log.clear()
            self.progress_bar.setValue(0)
            
            self.worker = CarvingThread(fname)
            self.worker.log_signal.connect(self.update_log)
            self.worker.progress_signal.connect(self.update_progress)
            self.worker.finished_signal.connect(self.on_finished)
            self.worker.start()

    def update_log(self, msg):
        self.txt_log.append(msg)
        sb = self.txt_log.verticalScrollBar()
        sb.setValue(sb.maximum())

    def update_progress(self, val):
        self.progress_bar.setValue(val)

    def on_finished(self):
        self.btn_load.setEnabled(True)
        self.btn_load.setText("Load Image & Start Carving")
        QMessageBox.information(self, "Complete", "Carving process finished.\nPlease check the 'recovered_files' folder.")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    # 팝업창 전역 테마 설정
    dark_palette = QPalette()
    dark_palette.setColor(QPalette.ColorRole.Window, QColor(43, 43, 43))
    dark_palette.setColor(QPalette.ColorRole.WindowText, Qt.GlobalColor.white)
    dark_palette.setColor(QPalette.ColorRole.Base, QColor(30, 30, 30))
    dark_palette.setColor(QPalette.ColorRole.AlternateBase, QColor(43, 43, 43))
    dark_palette.setColor(QPalette.ColorRole.ToolTipBase, Qt.GlobalColor.white)
    dark_palette.setColor(QPalette.ColorRole.ToolTipText, Qt.GlobalColor.white)
    dark_palette.setColor(QPalette.ColorRole.Text, Qt.GlobalColor.white)
    dark_palette.setColor(QPalette.ColorRole.Button, QColor(43, 43, 43))
    dark_palette.setColor(QPalette.ColorRole.ButtonText, Qt.GlobalColor.white)
    dark_palette.setColor(QPalette.ColorRole.BrightText, Qt.GlobalColor.red)
    dark_palette.setColor(QPalette.ColorRole.Link, QColor(0, 122, 204))
    dark_palette.setColor(QPalette.ColorRole.Highlight, QColor(0, 122, 204))
    dark_palette.setColor(QPalette.ColorRole.HighlightedText, Qt.GlobalColor.black)
    app.setPalette(dark_palette)

    ex = ForensicToolGUI()
    ex.show()
    sys.exit(app.exec())