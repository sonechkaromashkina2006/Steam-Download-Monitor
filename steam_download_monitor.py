import os
import re
import time
from pathlib import Path
from datetime import datetime

class SteamDownloadMonitor:
    def __init__(self):
        self.steam_path = Path("C:/Program Files (x86)/Steam")
        self.log_path = self.steam_path / "logs" / "content_log.txt"
        self.last_position = 0
        self.current_app_id = None
        self.game_names_cache = {}
        
    def get_game_name(self, app_id):
        """Получает название игры по AppID"""
        
        if app_id in self.game_names_cache:
            return self.game_names_cache[app_id]
        
        
        name = self._get_name_from_acf(app_id)
        if name:
            self.game_names_cache[app_id] = name
            return name
        
        
        return f"AppID: {app_id}"
    
    def _get_name_from_acf(self, app_id):
        """Ищет название в файле appmanifest_*.acf"""
        acf_file = self.steam_path / "steamapps" / f"appmanifest_{app_id}.acf"
        
        if acf_file.exists():
            try:
                with open(acf_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    
                    
                    name_match = re.search(r'"name"\s+"([^"]+)"', content)
                    if name_match:
                        return name_match.group(1)
                    
                    
                    dir_match = re.search(r'"installdir"\s+"([^"]+)"', content)
                    if dir_match:
                        return dir_match.group(1)
            except:
                pass
        
        return None
    
    def parse_log_line(self, line):
        """Парсит строку лога"""
        result = {}
        
        
        app_match = re.search(r'AppID (\d+)', line)
        if app_match:
            result['app_id'] = app_match.group(1)
            self.current_app_id = result['app_id']
        
        
        speed_match = re.search(r'Current download rate: ([\d\.]+) Mbps', line)
        if speed_match:
            speed = float(speed_match.group(1))
            result['speed_mbps'] = speed
            result['status'] = 'downloading' if speed > 0.001 else 'paused'
        
        
        progress_match = re.search(r'([\d\.]+)% of (\d+[\.,]\d+\s*\w?B)', line)
        if progress_match:
            result['progress'] = float(progress_match.group(1))
            result['size'] = progress_match.group(2)
        
        return result
    
    def monitor(self, duration_minutes=5):
        """Основной мониторинг"""
        print("="*60)
        print("STEAM DOWNLOAD MONITOR")
        print("="*60)
        
        if not self.log_path.exists():
            print(f"[ERROR] Файл не найден: {self.log_path}")
            return
        
        print(f"[INFO] Мониторинг: {self.log_path}")
        print(f"[INFO] Длительность: {duration_minutes} минут")
        print("[INFO] Нажмите Ctrl+C для остановки\n")
        
        start_time = time.time()
        update_count = 0
        
        try:
            while time.time() - start_time < duration_minutes * 60:
                
                with open(self.log_path, 'r', encoding='utf-8', errors='ignore') as f:
                    f.seek(self.last_position)
                    new_lines = f.readlines()
                    self.last_position = f.tell()
                
                
                for line in new_lines:
                    data = self.parse_log_line(line)
                    
                    if data:
                        update_count += 1
                        timestamp = datetime.now().strftime("%H:%M:%S")
                        
                        
                        if 'app_id' in data:
                            game_name = self.get_game_name(data['app_id'])
                            print(f"\n[{timestamp}] {'='*40}")
                            print(f"[{timestamp}] Игра: {game_name}")
                        
                        if 'status' in data:
                            status = "ЗАГРУЗКА" if data['status'] == 'downloading' else " ПАУЗА"
                            print(f"[{timestamp}] Статус: {status}")
                        
                        if 'speed_mbps' in data:
                            speed = data['speed_mbps']
                            if speed > 0.001:
                                print(f"[{timestamp}] Скорость: {speed:.3f} Mbps")
                            else:
                                print(f"[{timestamp}] Скорость: 0 Mbps")
                        
                        if 'progress' in data and 'size' in data:
                            print(f"[{timestamp}] Прогресс: {data['progress']}% из {data['size']}")
                
                
                if update_count == 0 and (time.time() - start_time) > 30:
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    print(f"[{timestamp}] Ожидание данных...")
                
                time.sleep(5)  
                
        except KeyboardInterrupt:
            print("\n[INFO] Остановлено")
        
        
        print("\n" + "="*60)
        print(f"Итог: {update_count} событий загрузи")
        if self.current_app_id:
            print(f"Последняя игра: {self.get_game_name(self.current_app_id)}")
        print("="*60)


def scan_installed_games():
    """Сканирует установленные игры для отладки"""
    steamapps = Path("C:/Program Files (x86)/Steam/steamapps")
    acf_files = list(steamapps.glob("appmanifest_*.acf"))
    
    print(f"\n[DEBUG] Найдено {len(acf_files)} .acf файлов:")
    for acf in acf_files[:10]:  
        app_id = acf.stem.replace("appmanifest_", "")
        
        try:
            with open(acf, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                name_match = re.search(r'"name"\s+"([^"]+)"', content)
                name = name_match.group(1) if name_match else "Unknown"
                print(f"  {app_id}: {name}")
        except:
            print(f"  {app_id}: (ошибка чтения)")

if __name__ == "__main__":
    
    scan_installed_games()
    
    monitor = SteamDownloadMonitor()
    
    print("\n" + "="*60)
    print("ЗАПУСК МОНИТОРИНГА")
    print("="*60)
    
    input("Нажмите Enter чтобы начать...")
    
    monitor.monitor(duration_minutes=5)
    
    input("\nНажмите Enter для выхода...")