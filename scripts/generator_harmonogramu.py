#!/usr/bin/env python3
"""
Generator Harmonogramu - BWS Kielce Montaż 2025
===============================================

Analizuje zadania z BWS_master_tasks.json i generuje szczegółowy harmonogram
montażu z podziałem na osoby i czas.
"""

import json
import csv
from datetime import datetime, timedelta
from typing import Dict, List, Any
import os

class HarmonogramGenerator:
    def __init__(self):
        self.zadania = []
        self.zespol = {
            "Natalia": {"specjalizacja": "montaż", "dostepnosc": "pełna"},
            "Dorota": {"specjalizacja": "montaż", "dostepnosc": "pełna"},
            "Dominika": {"specjalizacja": "montaż", "dostepnosc": "pełna"},
            "Maja": {"specjalizacja": "montaż", "dostepnosc": "pełna"},
            "Bartek": {"specjalizacja": "koordynacja", "dostepnosc": "pełna"},
            "Norbert": {"specjalizacja": "nadzor", "dostepnosc": "pełna"}
        }
        
    def wczytaj_zadania(self, sciezka_json: str):
        """Wczytuje zadania z pliku JSON"""
        try:
            with open(sciezka_json, 'r', encoding='utf-8') as f:
                self.zadania = json.load(f)
            print(f"✅ Wczytano {len(self.zadania)} zadań z {sciezka_json}")
        except Exception as e:
            print(f"❌ Błąd wczytywania zadań: {e}")
            
    def filtruj_zadania_montazowe(self) -> List[Dict]:
        """Filtruje zadania związane z montażem na miejscu"""
        zadania_montazowe = []
        
        for zadanie in self.zadania:
            # Sprawdź czy zadanie dotyczy montażu na miejscu
            if self._czy_zadanie_montazowe(zadanie):
                zadania_montazowe.append(zadanie)
                
        print(f"📋 Znaleziono {len(zadania_montazowe)} zadań montażowych")
        return zadania_montazowe
    
    def _czy_zadanie_montazowe(self, zadanie: Dict) -> bool:
        """Sprawdza czy zadanie dotyczy montażu na miejscu"""
        tytul = zadanie.get('title', '').lower()
        owner = zadanie.get('owner', '').lower()
        area = zadanie.get('area', '').lower()
        
        # Słowa kluczowe montażu
        slowa_montaz = ['montaż', 'instalacja', 'rozpoczęcie montażu', 'kontynuacja montażu', 
                       'zakończenie montażu', 'montaż paneli', 'montaż podkładu', 'montaż kieszeni',
                       'montaż ścianek', 'montaż wysp', 'sadzenie roślin', 'finalna aranżacja']
        
        # Sprawdź tytuł
        for slowo in slowa_montaz:
            if slowo in tytul:
                return True
                
        # Sprawdź właściciela
        if 'montaż' in owner or 'ogrodnictwo' in owner:
            return True
            
        return False
    
    def generuj_harmonogram(self, zadania_montazowe: List[Dict]) -> List[Dict]:
        """Generuje harmonogram na podstawie zadań montażowych"""
        harmonogram = []
        
        # Daty montażu
        daty_montazu = [
            datetime(2025, 8, 30),  # Sobota
            datetime(2025, 8, 31),  # Niedziela  
            datetime(2025, 9, 1)    # Poniedziałek
        ]
        
        # Godziny pracy
        godziny_pracy = {
            'start': 8,  # 8:00
            'end': 18,   # 18:00
            'przerwa': 12  # 12:00-13:00
        }
        
        # Podziel zadania na dni
        zadania_na_dzien = len(zadania_montazowe) // len(daty_montazu)
        
        for i, data in enumerate(daty_montazu):
            start_idx = i * zadania_na_dzien
            end_idx = start_idx + zadania_na_dzien if i < len(daty_montazu) - 1 else len(zadania_montazowe)
            
            zadania_dnia = zadania_montazowe[start_idx:end_idx]
            
            # Przydziel zadania do godzin
            czas_dostepny = (godziny_pracy['end'] - godziny_pracy['start']) * 60  # w minutach
            czas_na_zadanie = czas_dostepny // len(zadania_dnia) if zadania_dnia else 0
            
            for j, zadanie in enumerate(zadania_dnia):
                czas_start = godziny_pracy['start'] * 60 + (j * czas_na_zadanie)
                czas_koniec = czas_start + czas_na_zadanie
                
                # Przeskocz przerwę obiadową
                if czas_start < godziny_pracy['przerwa'] * 60 < czas_koniec:
                    czas_start = godziny_pracy['przerwa'] * 60 + 60  # +1h
                    czas_koniec = czas_start + czas_na_zadanie
                
                harmonogram.append({
                    'data': data.strftime('%Y-%m-%d'),
                    'dzien_tygodnia': data.strftime('%A'),
                    'zadanie_id': zadanie.get('id', ''),
                    'tytul': zadanie.get('title', ''),
                    'czas_start': f"{czas_start // 60:02d}:{czas_start % 60:02d}",
                    'czas_koniec': f"{czas_koniec // 60:02d}:{czas_koniec % 60:02d}",
                    'czas_trwania_min': czas_na_zadanie,
                    'osoba': self._przydziel_osobe(zadanie),
                    'priorytet': self._okresl_priorytet(zadanie),
                    'zaleznosci': ', '.join(zadanie.get('dependencies', [])),
                    'uwagi': ''
                })
        
        return harmonogram
    
    def _przydziel_osobe(self, zadanie: Dict) -> str:
        """Przydziela zadanie do odpowiedniej osoby"""
        tytul = zadanie.get('title', '').lower()
        owner = zadanie.get('owner', '').lower()
        
        # Koordynacja i nadzór
        if 'koordynacja' in owner or 'norbert' in owner:
            return 'Norbert'
        elif 'koordynacja' in tytul or 'planowanie' in tytul:
            return 'Bartek'
        
        # Montaż - podziel między montażystów
        montazysci = ['Natalia', 'Dorota', 'Dominika', 'Maja']
        # Użyj ID zadania do deterministycznego przydziału
        zadanie_id = zadanie.get('id', '')
        if zadanie_id:
            idx = hash(zadanie_id) % len(montazysci)
            return montazysci[idx]
        
        return 'Natalia'  # domyślnie
    
    def _okresl_priorytet(self, zadanie: Dict) -> str:
        """Określa priorytet zadania"""
        tytul = zadanie.get('title', '').lower()
        
        if any(slowo in tytul for slowo in ['rozpoczęcie', 'podkład', 'konstrukcja']):
            return 'WYSOKI'
        elif any(slowo in tytul for slowo in ['finalna', 'końcowa', 'sprzątanie']):
            return 'NISKI'
        else:
            return 'ŚREDNI'
    
    def zapisz_harmonogram_csv(self, harmonogram: List[Dict], sciezka_wyjsciowa: str):
        """Zapisuje harmonogram do pliku CSV"""
        if not harmonogram:
            print("❌ Brak danych do zapisania")
            return
        
        # Utwórz folder jeśli nie istnieje
        os.makedirs(os.path.dirname(sciezka_wyjsciowa), exist_ok=True)
            
        with open(sciezka_wyjsciowa, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=harmonogram[0].keys())
            writer.writeheader()
            writer.writerows(harmonogram)
            
        print(f"✅ Zapisano harmonogram do {sciezka_wyjsciowa}")
    
    def generuj_raport_harmonogramu(self, harmonogram: List[Dict]) -> str:
        """Generuje raport tekstowy harmonogramu"""
        raport = "# 📅 Harmonogram Montażu - BWS Kielce 2025\n\n"
        raport += f"**Wygenerowano:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
        raport += f"**Liczba zadań:** {len(harmonogram)}\n\n"
        
        # Grupuj po dniach
        dni = {}
        for zadanie in harmonogram:
            data = zadanie['data']
            if data not in dni:
                dni[data] = []
            dni[data].append(zadanie)
        
        for data in sorted(dni.keys()):
            raport += f"## 📅 {data} ({dni[data][0]['dzien_tygodnia']})\n\n"
            
            for zadanie in dni[data]:
                raport += f"### {zadanie['czas_start']} - {zadanie['czas_koniec']} ({zadanie['osoba']})\n"
                raport += f"**{zadanie['tytul']}**\n"
                raport += f"Priorytet: {zadanie['priorytet']}\n"
                if zadanie['zaleznosci']:
                    raport += f"Zależności: {zadanie['zaleznosci']}\n"
                raport += "\n"
        
        return raport

def main():
    """Główna funkcja"""
    generator = HarmonogramGenerator()
    
    # Ścieżki - względne do folderu głównego projektu
    sciezka_json = "../zadania bws kielce/BWS_master_tasks.json"
    sciezka_csv = "data/harmonogram.csv"
    sciezka_raport = "docs/02_HARMONOGRAM.md"
    
    print("🚀 Generator Harmonogramu - BWS Kielce Montaż 2025")
    print("=" * 50)
    
    # Wczytaj zadania
    generator.wczytaj_zadania(sciezka_json)
    
    # Filtruj zadania montażowe
    zadania_montazowe = generator.filtruj_zadania_montazowe()
    
    if not zadania_montazowe:
        print("❌ Nie znaleziono zadań montażowych")
        return
    
    # Generuj harmonogram
    harmonogram = generator.generuj_harmonogram(zadania_montazowe)
    
    # Zapisz do CSV
    generator.zapisz_harmonogram_csv(harmonogram, sciezka_csv)
    
    # Generuj raport
    raport = generator.generuj_raport_harmonogramu(harmonogram)
    
    # Zapisz raport
    with open(sciezka_raport, 'w', encoding='utf-8') as f:
        f.write(raport)
    
    print(f"✅ Zapisano raport do {sciezka_raport}")
    print(f"📊 Wygenerowano harmonogram dla {len(harmonogram)} zadań")

if __name__ == "__main__":
    main()
