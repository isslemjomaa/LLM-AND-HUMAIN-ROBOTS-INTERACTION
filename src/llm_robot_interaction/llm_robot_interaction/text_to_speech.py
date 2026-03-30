#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from gtts import gTTS
import pygame
import tempfile
import os
import threading
import time

class HighQualityTTS(Node):
    def __init__(self):
        super().__init__('text_to_speech')
        self.subscription = self.create_subscription(
            String,
            'llm_responses',
            self.response_callback,
            10)
        
        # Initialiser pygame pour l'audio
        pygame.mixer.init()
        
        # File d'attente pour éviter les interruptions
        self.speech_queue = []
        self.is_speaking = False
        self.queue_thread = None
        
        self.get_logger().info("🔊 Synthèse vocale haute qualité initialisée (Google TTS)")
        self.get_logger().info("💡 Utilisation de voix Google naturelles")
    
    def response_callback(self, msg):
        text = msg.data
        self.get_logger().info(f"📢 Texte à synthétiser: {text}")
        
        # Nettoyer le texte
        cleaned_text = self.clean_text(text)
        
        # Ajouter à la file d'attente
        self.speech_queue.append(cleaned_text)
        
        # Démarrer le traitement de la file d'attente si pas déjà en cours
        if not self.is_speaking:
            self.process_queue()
    
    def clean_text(self, text):
        """Nettoie le texte pour une meilleure synthèse"""
        # Limiter la longueur
        if len(text) > 200:
            sentences = text.split('.')
            if len(sentences) > 2:
                text = '. '.join(sentences[:2]) + '.'
            else:
                text = text[:197] + '...'
        
        # Supprimer les caractères problématiques
        import re
        text = re.sub(r'[**__`#]', '', text)  # Supprimer le markdown
        text = re.sub(r'\s+', ' ', text)      # Espaces multiples
        text = text.strip()
        
        return text
    
    def process_queue(self):
        """Traite la file d'attente de parole"""
        if self.is_speaking or not self.speech_queue:
            return
        
        self.is_speaking = True
        
        def speak_thread():
            while self.speech_queue and self.is_speaking:
                text = self.speech_queue.pop(0)
                self.speak_text(text)
                
                # Petite pause entre les phrases
                if self.speech_queue:
                    time.sleep(0.5)
            
            self.is_speaking = False
        
        self.queue_thread = threading.Thread(target=speak_thread)
        self.queue_thread.daemon = True
        self.queue_thread.start()
    
    def speak_text(self, text):
        """Synthétise et lit le texte avec Google TTS"""
        try:
            self.get_logger().info(f"🎵 Synthèse en cours: '{text}'")
            
            # Créer un fichier audio temporaire avec gTTS
            tts = gTTS(text=text, lang='fr', slow=False)
            
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp_file:
                temp_filename = tmp_file.name
                tts.save(temp_filename)
            
            # Charger et jouer le fichier audio
            pygame.mixer.music.load(temp_filename)
            pygame.mixer.music.play()
            
            # Attendre la fin de la lecture
            while pygame.mixer.music.get_busy():
                time.sleep(0.1)
            
            # Nettoyer le fichier temporaire
            try:
                os.unlink(temp_filename)
            except:
                pass
            
            self.get_logger().info("✅ Synthèse terminée")
            
        except Exception as e:
            self.get_logger().error(f"❌ Erreur synthèse: {e}")
            # Fallback vers espeak
            self.fallback_espeak(text)
    
    def fallback_espeak(self, text):
        """Fallback vers espeak si Google TTS échoue"""
        try:
            import subprocess
            # Version améliorée de espeak
            subprocess.run([
                'espeak',
                '-v', 'fr+f3',      # Meilleure voix française
                '-s', '140',        # Vitesse optimale
                '-p', '65',         # Hauteur
                '-a', '100',        # Volume
                '-g', '10',         # Pauses
                '--punct',          # Prononcer la ponctuation
                text
            ], check=True)
        except Exception as e:
            self.get_logger().error(f"❌ Erreur espeak: {e}")

def main():
    rclpy.init()
    node = HighQualityTTS()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("Arrêt de la synthèse vocale")
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()