"""
Client de test pour l'API REST de reconnaissance faciale
=======================================================

Script complet pour tester tous les endpoints de l'API :
- Tests de santé et disponibilité
- Upload et reconnaissance d'images
- Gestion CRUD des visages
- Monitoring et statistiques
- Tests de performance

Usage: python test_api_client.py

Auteur: Assistant IA
Date: 2025-01-08
"""

import os
import time
import base64
import requests
import json
from io import BytesIO
from PIL import Image, ImageDraw
import cv2
import numpy as np
from datetime import datetime

class APITestClient:
    """Client de test pour l'API de reconnaissance faciale"""
    
    def __init__(self, base_url="http://localhost:8000"):
        """
        Initialisation du client de test
        
        Args:
            base_url (str): URL de base de l'API
        """
        self.base_url = base_url
        self.session = requests.Session()
        self.test_results = []
        
        print("🧪 Client de test API initialisé")
        print(f"🌐 URL de base: {base_url}")
        print("=" * 50)
    
    def log_test(self, test_name, success, details="", response_time=None):
        """Enregistre le résultat d'un test"""
        result = {
            "test": test_name,
            "success": success,
            "details": details,
            "response_time": response_time,
            "timestamp": datetime.now().isoformat()
        }
        self.test_results.append(result)
        
        status = "✅ PASS" if success else "❌ FAIL"
        time_info = f" ({response_time:.0f}ms)" if response_time else ""
        print(f"{status} {test_name}{time_info}")
        if details and not success:
            print(f"    Details: {details}")
    
    def test_api_health(self):
        """Test de santé de l'API"""
        print("\n🩺 Tests de santé de l'API")
        print("-" * 30)
        
        try:
            # Test de base - page d'accueil
            start_time = time.time()
            response = self.session.get(f"{self.base_url}/")
            response_time = (time.time() - start_time) * 1000
            
            if response.status_code == 200:
                data = response.json()
                self.log_test(
                    "Page d'accueil",
                    data.get("success", False),
                    f"Version: {data.get('data', {}).get('version', 'N/A')}",
                    response_time
                )
            else:
                self.log_test("Page d'accueil", False, f"Status: {response.status_code}")
            
            # Test de santé détaillé
            start_time = time.time()
            response = self.session.get(f"{self.base_url}/health")
            response_time = (time.time() - start_time) * 1000
            
            if response.status_code == 200:
                data = response.json()
                components = data.get("data", {}).get("components", {})
                all_ok = all(status == "OK" for status in components.values())
                
                self.log_test(
                    "Health check",
                    all_ok,
                    f"Composants: {len(components)} OK",
                    response_time
                )
            else:
                self.log_test("Health check", False, f"Status: {response.status_code}")
                
        except requests.RequestException as e:
            self.log_test("Connexion API", False, f"Erreur réseau: {str(e)}")
    
    def create_test_image(self, with_face=True):
        """Crée une image de test"""
        # Image de base 300x300 blanche
        image = Image.new('RGB', (300, 300), color='white')
        draw = ImageDraw.Draw(image)
        
        if with_face:
            # Dessine un visage simple
            # Tête (cercle)
            draw.ellipse([100, 80, 200, 180], fill='peachpuff', outline='black')
            # Yeux
            draw.ellipse([120, 110, 130, 120], fill='black')
            draw.ellipse([170, 110, 180, 120], fill='black')
            # Nez
            draw.line([150, 130, 150, 140], fill='black', width=2)
            # Bouche
            draw.arc([130, 150, 170, 170], 0, 180, fill='black', width=2)
        else:
            # Juste un rectangle coloré
            draw.rectangle([50, 50, 250, 250], fill='lightblue', outline='black')
        
        # Conversion en bytes
        buffer = BytesIO()
        image.save(buffer, format='JPEG')
        return buffer.getvalue()
    
    def test_recognition_endpoints(self):
        """Test des endpoints de reconnaissance"""
        print("\n🔍 Tests de reconnaissance")
        print("-" * 30)
        
        # Test upload d'image
        try:
            test_image = self.create_test_image(with_face=True)
            files = {"file": ("test.jpg", test_image, "image/jpeg")}
            
            start_time = time.time()
            response = self.session.post(f"{self.base_url}/recognize/image", files=files)
            response_time = (time.time() - start_time) * 1000
            
            if response.status_code == 200:
                data = response.json()
                faces_count = data.get("faces_detected", 0)
                self.log_test(
                    "Upload image",
                    data.get("success", False),
                    f"Visages détectés: {faces_count}",
                    response_time
                )
            else:
                self.log_test("Upload image", False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_test("Upload image", False, f"Erreur: {str(e)}")
        
        # Test base64
        try:
            test_image = self.create_test_image(with_face=True)
            image_b64 = base64.b64encode(test_image).decode('utf-8')
            
            start_time = time.time()
            response = self.session.post(
                f"{self.base_url}/recognize/base64",
                data={"image_data": image_b64}
            )
            response_time = (time.time() - start_time) * 1000
            
            if response.status_code == 200:
                data = response.json()
                self.log_test(
                    "Reconnaissance base64",
                    data.get("success", False),
                    f"Traitement: {data.get('processing_time', 0):.0f}ms",
                    response_time
                )
            else:
                self.log_test("Reconnaissance base64", False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_test("Reconnaissance base64", False, f"Erreur: {str(e)}")
    
    def test_face_management(self):
        """Test de gestion des visages"""
        print("\n👤 Tests de gestion des visages")
        print("-" * 30)
        
        # Lister les visages
        try:
            start_time = time.time()
            response = self.session.get(f"{self.base_url}/faces")
            response_time = (time.time() - start_time) * 1000
            
            if response.status_code == 200:
                data = response.json()
                persons_count = len(data.get("data", {}).get("persons", []))
                self.log_test(
                    "Lister visages",
                    data.get("success", False),
                    f"Personnes: {persons_count}",
                    response_time
                )
            else:
                self.log_test("Lister visages", False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_test("Lister visages", False, f"Erreur: {str(e)}")
        
        # Ajouter un visage de test
        test_person_name = f"TestPerson_{int(time.time())}"
        try:
            test_image = self.create_test_image(with_face=True)
            files = {"file": ("test_face.jpg", test_image, "image/jpeg")}
            data = {"name": test_person_name}
            
            start_time = time.time()
            response = self.session.post(
                f"{self.base_url}/faces/add",
                files=files,
                data=data
            )
            response_time = (time.time() - start_time) * 1000
            
            if response.status_code == 200:
                result = response.json()
                self.log_test(
                    "Ajouter visage",
                    result.get("success", False),
                    f"Personne: {test_person_name}",
                    response_time
                )
                
                # Test de suppression
                start_time = time.time()
                delete_response = self.session.delete(f"{self.base_url}/faces/{test_person_name}")
                delete_time = (time.time() - start_time) * 1000
                
                if delete_response.status_code == 200:
                    delete_result = delete_response.json()
                    self.log_test(
                        "Supprimer visage",
                        delete_result.get("success", False),
                        f"Supprimé: {test_person_name}",
                        delete_time
                    )
                else:
                    self.log_test("Supprimer visage", False, f"Status: {delete_response.status_code}")
                    
            else:
                self.log_test("Ajouter visage", False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_test("Ajouter visage", False, f"Erreur: {str(e)}")
    
    def test_monitoring(self):
        """Test des endpoints de monitoring"""
        print("\n📊 Tests de monitoring")
        print("-" * 30)
        
        # Test statistiques
        try:
            start_time = time.time()
            response = self.session.get(f"{self.base_url}/stats")
            response_time = (time.time() - start_time) * 1000
            
            if response.status_code == 200:
                data = response.json()
                self.log_test(
                    "Statistiques",
                    True,
                    f"Uptime: {data.get('uptime', 'N/A')}",
                    response_time
                )
            else:
                self.log_test("Statistiques", False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_test("Statistiques", False, f"Erreur: {str(e)}")
        
        # Test monitoring live
        try:
            start_time = time.time()
            response = self.session.get(f"{self.base_url}/monitoring/live")
            response_time = (time.time() - start_time) * 1000
            
            if response.status_code == 200:
                data = response.json()
                self.log_test(
                    "Monitoring live",
                    data.get("success", False),
                    "Données temps réel OK",
                    response_time
                )
            else:
                self.log_test("Monitoring live", False, f"Status: {response.status_code}")
                
        except Exception as e:
            self.log_test("Monitoring live", False, f"Erreur: {str(e)}")
    
    def test_performance(self):
        """Test de performance"""
        print("\n⚡ Tests de performance")
        print("-" * 30)
        
        # Test de charge légère
        try:
            test_image = self.create_test_image(with_face=True)
            files = {"file": ("perf_test.jpg", test_image, "image/jpeg")}
            
            times = []
            success_count = 0
            
            for i in range(5):
                try:
                    start_time = time.time()
                    response = self.session.post(f"{self.base_url}/recognize/image", files=files)
                    response_time = (time.time() - start_time) * 1000
                    times.append(response_time)
                    
                    if response.status_code == 200:
                        success_count += 1
                        
                except Exception:
                    pass
            
            if times:
                avg_time = sum(times) / len(times)
                min_time = min(times)
                max_time = max(times)
                
                self.log_test(
                    "Test de charge",
                    success_count == 5,
                    f"Moy: {avg_time:.0f}ms, Min: {min_time:.0f}ms, Max: {max_time:.0f}ms",
                    avg_time
                )
            else:
                self.log_test("Test de charge", False, "Aucune réponse obtenue")
                
        except Exception as e:
            self.log_test("Test de charge", False, f"Erreur: {str(e)}")
    
    def test_error_handling(self):
        """Test de gestion d'erreurs"""
        print("\n🚨 Tests de gestion d'erreurs")
        print("-" * 30)
        
        # Test endpoint inexistant
        try:
            response = self.session.get(f"{self.base_url}/nonexistent")
            self.log_test(
                "Endpoint inexistant",
                response.status_code == 404,
                f"Status: {response.status_code}"
            )
        except Exception as e:
            self.log_test("Endpoint inexistant", False, f"Erreur: {str(e)}")
        
        # Test image invalide
        try:
            files = {"file": ("invalid.txt", b"invalid data", "text/plain")}
            response = self.session.post(f"{self.base_url}/recognize/image", files=files)
            self.log_test(
                "Image invalide",
                response.status_code in [400, 500],
                f"Status: {response.status_code}"
            )
        except Exception as e:
            self.log_test("Image invalide", False, f"Erreur: {str(e)}")
    
    def run_all_tests(self):
        """Lance tous les tests"""
        print("🚀 Lancement de tous les tests API")
        print("=" * 50)
        
        start_time = time.time()
        
        # Exécution des tests
        self.test_api_health()
        self.test_recognition_endpoints()
        self.test_face_management()
        self.test_monitoring()
        self.test_performance()
        self.test_error_handling()
        
        # Génération du rapport final
        total_time = time.time() - start_time
        self._generate_report(total_time)
    
    def _generate_report(self, total_time):
        """Génère le rapport final des tests"""
        print("\n" + "=" * 50)
        print("📋 RAPPORT FINAL DES TESTS")
        print("=" * 50)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for r in self.test_results if r["success"])
        failed_tests = total_tests - passed_tests
        success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        print(f"📊 Statistiques:")
        print(f"   • Total des tests: {total_tests}")
        print(f"   • Tests réussis: {passed_tests}")
        print(f"   • Tests échoués: {failed_tests}")
        print(f"   • Taux de succès: {success_rate:.1f}%")
        print(f"   • Temps total: {total_time:.2f}s")
        
        if failed_tests > 0:
            print(f"\n❌ Tests échoués:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"   • {result['test']}: {result['details']}")
        
        print(f"\n🎯 Statut global: {'SUCCÈS' if failed_tests == 0 else 'ÉCHEC'}")
        
        # Sauvegarde du rapport JSON
        try:
            report_file = f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump({
                    "summary": {
                        "total_tests": total_tests,
                        "passed": passed_tests,
                        "failed": failed_tests,
                        "success_rate": success_rate,
                        "total_time": total_time
                    },
                    "results": self.test_results
                }, f, indent=2, ensure_ascii=False)
            print(f"📁 Rapport sauvegardé: {report_file}")
        except Exception as e:
            print(f"⚠️ Erreur sauvegarde rapport: {e}")


def main():
    """Point d'entrée principal"""
    print("🧪 Client de test API - Système de reconnaissance faciale")
    print("=" * 60)
    
    # Vérification que l'API est accessible
    try:
        response = requests.get("http://localhost:8000/", timeout=5)
        if response.status_code != 200:
            print("❌ L'API n'est pas accessible sur http://localhost:8000")
            print("💡 Assurez-vous que l'API est démarrée avec: python api_rest.py")
            return
    except requests.RequestException:
        print("❌ Impossible de se connecter à l'API sur http://localhost:8000")
        print("💡 Démarrez d'abord l'API avec: python api_rest.py")
        return
    
    # Lancement des tests
    client = APITestClient()
    client.run_all_tests()


if __name__ == "__main__":
    main()