import cv2
import numpy as np
from .dashboard import Dashboard
from .themes import COLORS, ALERT_COLORS, FONTS

class DisplayManager:
    def __init__(self, config):
        self.config = config
        self.dashboard = Dashboard(config)
        self.show_dashboard = True
        self.window_name = "Driver Safety Monitor"
        
        cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(self.window_name, config['display']['window_width'], config['display']['window_height'])

    def render_frame(self, frame, face_data, analytics, alert_history, is_audio_playing=False):
        """Main rendering pipeline."""
        
        # 1. Draw Face Overlays
        if face_data.get('face_detected') and face_data.get('landmarks'):
            self._draw_face_landmarks(frame, face_data['landmarks'], frame.shape[1], frame.shape[0])
            
        # 2. Draw Dashboard
        if self.show_dashboard:
            self.dashboard.render(frame, analytics, face_data.get('ear_history', []))
            
        # 3. Draw Audio Indicator
        if is_audio_playing:
            self._draw_audio_indicator(frame)

        # 4. Draw Active Alerts (Large Overlay)
        # Check if there's a recent alert in history (last 2 seconds)
        import time
        if alert_history:
            last = alert_history[-1]
            if time.time() - last['timestamp'] < 3.0: # Show for 3 seconds
                self._draw_alert_popup(frame, last)
        
        return frame

    def _draw_audio_indicator(self, frame):
        h, w = frame.shape[:2]
        text = "SOUND PLAYING"
        font = FONTS['body']
        scale = 0.8
        thickness = 2
        color = COLORS['success'] # Green
        
        (tw, th), _ = cv2.getTextSize(text, font, scale, thickness)
        
        # Bottom left corner
        x = 20
        y = h - 20
        
        # Background box for better visibility
        cv2.rectangle(frame, (x-10, y-th-10), (x+tw+10, y+10), (0,0,0), -1)
        cv2.putText(frame, text, (x, y), font, scale, color, thickness)

    def show(self):
        """Update window and handle keypress."""
        # cv2.imshow is called in main loop on the frame processed by render_frame
        # Actually easier if render_frame returns frame and main calls imshow
        # But let's wrap imshow here for cleaner main
        pass

    def _draw_face_landmarks(self, frame, face, w, h):
        # Draw eyes (Green)
        # Indices should match FaceMonitor
        LEFT_EYE = [33, 160, 158, 133, 153, 144]
        RIGHT_EYE = [362, 385, 387, 263, 373, 380]
        
        for idx in LEFT_EYE + RIGHT_EYE:
            pt = face[idx]
            cv2.circle(frame, (int(pt.x*w), int(pt.y*h)), 1, (0, 255, 0), -1)

    def _draw_alert_popup(self, frame, alert):
        h, w = frame.shape[:2]
        
        # Red overlay
        overlay = frame.copy()
        color = ALERT_COLORS.get(alert['type'], COLORS['danger'])
        
        # Draw band across center
        cv2.rectangle(overlay, (0, h//2 - 60), (w, h//2 + 60), color, -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
        
        # Text
        message = alert['message']
        (tw, th), _ = cv2.getTextSize(message, FONTS['alert'], 1.2, 2)
        cv2.putText(frame, message, (w//2 - tw//2, h//2 + 10), FONTS['alert'], 1.2, (255,255,255), 2)
