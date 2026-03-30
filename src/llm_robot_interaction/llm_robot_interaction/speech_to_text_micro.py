#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import speech_recognition as sr
import threading
import time

class SpeechToTextMicro(Node):
    def __init__(self):
        super().__init__('speech_to_text')
        self.publisher_ = self.create_publisher(String, 'voice_input', 10)
        
        self.recognizer = sr.Recognizer()
        self.is_listening = True
        
        self.get_logger().info("🎤 Initialisation de la reconnaissance vocale...")
        
        try:
            # Configuration du microphone
            self.microphone = sr.Microphone()
            
            # Ajustement du bruit ambiant
            self.get_logger().info("🔧 Ajustement du bruit ambiant...")
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=2)
            
            self.get_logger().info("✅ Microphone initialisé avec succès")
            self.get_logger().info("🎧 Je vous écoute... Parlez maintenant!")
            
            # Démarrer l'écoute dans un thread séparé
            self.listening_thread = threading.Thread(target=self.listen_loop)
            self.listening_thread.daemon = True
            self.listening_thread.start()
            
        except Exception as e:
            self.get_logger().error(f"❌ Erreur d'initialisation microphone: {e}")
            self.get_logger().info("🔧 Passage en mode manuel")
            self.microphone = None
            self.create_timer(10.0, self.fallback_demo)
    
    def listen_loop(self):
        """Boucle d'écoute principale"""
        while rclpy.ok() and self.microphone and self.is_listening:
            try:
                self.get_logger().info("🎤 Écoute active... Parlez! (timeout: 10s)")
                
                with self.microphone as source:
                    # Écoute avec timeout
                    audio = self.recognizer.listen(source, timeout=10, phrase_time_limit=8)
                
                # Reconnaissance vocale
                self.get_logger().info("🔄 Traitement de l'audio...")
                text = self.recognizer.recognize_google(audio, language='fr-FR')
                
                self.get_logger().info(f"✅ Texte reconnu: '{text}'")
                
                # Publication du message
                msg = String()
                msg.data = text
                self.publisher_.publish(msg)
                
            except sr.WaitTimeoutError:
                # Timeout normal - continuer l'écoute
                self.get_logger().info("⏰ Timeout - en attente de parole...")
                continue
                
            except sr.UnknownValueError:
                self.get_logger().warning("❌ Impossible de comprendre l'audio")
                self.get_logger().info("💡 Essayez de parler plus clairement")
                
            except sr.RequestError as e:
                self.get_logger().error(f"🌐 Erreur réseau: {e}")
                self.get_logger().info("🔧 Vérifiez votre connexion Internet")
                
            except Exception as e:
                self.get_logger().error(f"⚠️ Erreur reconnaissance: {str(e)}")
                time.sleep(2)  # Pause avant réessayer
    
    def fallback_demo(self):
        """Mode démonstration si le micro ne fonctionne pas"""
        demo_commands = [
            "bonjour je suis le robot",
            "avance s'il te plaît", 
            "stop maintenant",
            "aide-moi"
        ]
        for cmd in demo_commands:
            self.get_logger().info(f"🎮 DÉMO: Simulation: '{cmd}'")
            msg = String()
            msg.data = cmd
            self.publisher_.publish(msg)
            time.sleep(8)
    
    def destroy_node(self):
        self.is_listening = False
        super().destroy_node()

def main():
    rclpy.init()
    node = SpeechToTextMicro()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("Arrêt de la reconnaissance vocale")
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()