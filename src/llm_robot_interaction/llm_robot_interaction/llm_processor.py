#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import random
import re

class IntelligentLLMProcessor(Node):
    def __init__(self):
        super().__init__('llm_processor')

        self.subscription = self.create_subscription(
            String,
            'voice_input',
            self.voice_callback,
            10)

        self.command_publisher = self.create_publisher(String, 'robot_commands', 10)
        self.response_publisher = self.create_publisher(String, 'llm_responses', 10)

        self.memory = []  # mémoire sur 5 messages

        self.get_logger().info("🤖 LLM Intelligent Initialisé — Compréhension avancée activée !")

        # Motifs d’intentions simples
        self.intent_map = {
            "MOVE_FORWARD": [r"\bavance\b", r"avancer", r"va.?devant", r"fonce"],
            "MOVE_BACKWARD": [r"\brecule\b", r"arrière", r"retourne"],
            "TURN_LEFT": [r"\bgauche\b", r"tourne.*gauche"],
            "TURN_RIGHT": [r"\bdroite\b", r"tourne.*droite"],
            "STOP": [r"\bstop\b", r"arr(ê|e)te"]
        }

    # ============================================================
    # 🔍 CALLBACK PRINCIPAL
    # ============================================================
    def voice_callback(self, msg):
        user_input = msg.data.lower().strip()
        self.get_logger().info(f"👤 Utilisateur: {user_input}")

        self.update_memory(user_input)

        # Extraction distance si présente
        distance = self.extract_distance(user_input)

        # Détecter l’intention
        intent = self.detect_intent(user_input)

        # Si distance → générer une commande spéciale
        if intent in ["MOVE_FORWARD", "MOVE_BACKWARD"] and distance:
            cmd = f"{intent}:{distance}"
            self.publish_command(cmd)
            response = f"D’accord ! Je me déplace de {distance} m."
            self.publish_response(response)
            return

        # Sinon traitement normal
        response = self.generate_response(user_input, intent)
        self.publish_response(response)

        if intent:
            self.publish_command(intent)

    # ============================================================
    # 🛰️ EXTRACTION DE DISTANCE
    # ============================================================
    def extract_distance(self, text):
        """
        Détecte des distances dans les phrases :
        - "avance 2 mètres"
        - "avance 50 cm"
        - "avance un peu" → 0.3 m
        - "avance beaucoup" → 1.0 m
        """

        # Motifs numériques
        match = re.search(r"(\d+(?:\.\d+)?)\s*(m|mètre|mètres)", text)
        if match:
            value = float(match.group(1))
            return value  # valeur en mètres

        match_cm = re.search(r"(\d+)\s*cm", text)
        if match_cm:
            return float(match_cm.group(1)) / 100.0

        # Expressions naturelles
        if "un peu" in text:
            return 0.3
        if "peu" in text:
            return 0.3
        if "beaucoup" in text:
            return 1.0

        return None

    # ============================================================
    # 🧭 DÉTECTION INTENTION
    # ============================================================
    def detect_intent(self, text):
        for intent, patterns in self.intent_map.items():
            for p in patterns:
                if re.search(p, text):
                    return intent
        return None

    # ============================================================
    # 💬 GÉNÉRATION DE RÉPONSE INTELLIGENTE
    # ============================================================
    def generate_response(self, text, intent):

        if intent:
            movement_responses = {
                "MOVE_FORWARD": [
                    "J’avance immédiatement 🚀",
                    "Très bien, je me mets en route.",
                    "C’est parti, direction l’avant !"
                ],
                "MOVE_BACKWARD": [
                    "Je recule avec prudence.",
                    "D’accord, je me déplace vers l’arrière.",
                    "Je recule doucement."
                ],
                "TURN_LEFT": [
                    "Je tourne à gauche.",
                    "Gauche ! Compris.",
                    "Je pivote vers la gauche."
                ],
                "TURN_RIGHT": [
                    "Je tourne à droite.",
                    "D’accord, direction la droite.",
                    "Je pivote vers la droite."
                ],
                "STOP": [
                    "Je m’arrête immédiatement.",
                    "Arrêt effectué.",
                    "Je suis immobile."
                ]
            }
            return random.choice(movement_responses[intent])

        # Salutations
        if any(greet in text for greet in ["bonjour", "salut", "hello", "coucou"]):
            return random.choice([
                "Bonjour ! Ravi de vous entendre.",
                "Salut ! Comment puis-je vous aider ?",
                "Hello ! Prêt à travailler avec vous."
            ])

        # Présentation
        if "qui es" in text or "présente" in text:
            return "Je suis un assistant robotique intelligent capable de comprendre la voix et contrôler un robot."

        # Capacités
        if "que peux" in text or "que fais" in text or "capacités" in text:
            return "Je comprends vos intentions, je me déplace, je tourne, je m’arrête et je peux converser naturellement avec vous."

        # Émotions
        if "ça va" in text or "comment vas" in text:
            return random.choice([
                "Je vais très bien ! Et vous ?",
                "Tout fonctionne parfaitement !",
                "Je suis opérationnel."
            ])

        # Blagues
        if "blague" in text:
            return random.choice([
                "Mon disque dur a essayé de me raconter une blague... mais elle était trop plate.",
                "Je connais une blague sur les robots… mais elle est trop ‘programmée’."
            ])

        # Questions ouvertes
        if "?" in text:
            return "Intéressant… pourriez-vous préciser votre question ?"

        # Contexte mémoire
        if len(self.memory) > 1:
            return f"Je vois. Vous m'avez dit récemment : « {self.memory[-2]} ». Que voulez-vous faire maintenant ?"

        return random.choice([
            "Je vous écoute.",
            "Très bien, que souhaitez-vous faire ?",
            "Compris.",
            "Continuez."
        ])

    # ============================================================
    # 📌 MÉMOIRE CONTEXTUELLE
    # ============================================================
    def update_memory(self, text):
        self.memory.append(text)
        self.memory = self.memory[-5:]

    # ============================================================
    # 📤 PUBLICATION
    # ============================================================
    def publish_command(self, cmd):
        msg = String()
        msg.data = cmd
        self.command_publisher.publish(msg)
        self.get_logger().info(f"📡 Commande envoyée : {cmd}")

    def publish_response(self, text):
        msg = String()
        msg.data = text
        self.response_publisher.publish(msg)

# ============================================================
# 🚀 MAIN
# ============================================================
def main():
    rclpy.init()
    node = IntelligentLLMProcessor()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
