import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk, filedialog
import subprocess
import threading
import os
import requests
from datetime import datetime
import random
import time

class IPCheckerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("IP Checker & Clean IP Finder - Full Version")
        self.root.geometry("1050x800")
        self.root.resizable(True, True)

        self.ip_list = []
        self.clean_ips = []
        self.is_checking = False

        self.create_widgets()

    def create_widgets(self):
        top_frame = tk.Frame(self.root)
        top_frame.pack(pady=10, fill=tk.X, padx=10)

        tk.Button(top_frame, text="📂 بارگذاری فایل IPها", command=self.load_ip_file, bg="lightblue", width=18).pack(side=tk.LEFT, padx=3)
        tk.Button(top_frame, text="▶ شروع بررسی IPها", command=self.start_check_ips, bg="lightgreen", width=18).pack(side=tk.LEFT, padx=3)
        tk.Button(top_frame, text="🌐 جستجوی IPهای تمیز (پیشرفته)", command=self.start_advanced_search, bg="yellow", width=22).pack(side=tk.LEFT, padx=3)
        tk.Button(top_frame, text="💾 ذخیره IPهای تمیز", command=self.save_clean_ips, bg="orange", width=18).pack(side=tk.LEFT, padx=3)
        tk.Button(top_frame, text="🗑️ Reset", command=self.reset_all, bg="lightcoral", width=12).pack(side=tk.LEFT, padx=3)

        # نوار پیشرفت با درصد
        progress_frame = tk.Frame(self.root)
        progress_frame.pack(pady=5, padx=10, fill=tk.X)
        self.progress = ttk.Progressbar(progress_frame, orient=tk.HORIZONTAL, length=800, mode='determinate')
        self.progress.pack(side=tk.LEFT, padx=(0, 10))
        self.percent_label = tk.Label(progress_frame, text="0%", font=("Arial", 10, "bold"), width=6)
        self.percent_label.pack(side=tk.LEFT)

        # کادر نمایش نتایج اصلی
        self.result_text = scrolledtext.ScrolledText(self.root, width=120, height=20, font=("Courier", 9))
        self.result_text.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

        self.result_text.tag_config("green", foreground="green", font=("Courier", 9, "bold"))
        self.result_text.tag_config("red", foreground="red", font=("Courier", 9, "bold"))
        self.result_text.tag_config("blue", foreground="blue", font=("Courier", 9, "bold"))

        # فریم پایین
        bottom_frame = tk.Frame(self.root)
        bottom_frame.pack(pady=5, fill=tk.X, padx=10)

        left_frame = tk.Frame(bottom_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        tk.Label(left_frame, text="✅ لیست IPهای تمیز پیدا شده:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
        self.clean_listbox = tk.Listbox(left_frame, height=6, bg="lightcyan")
        self.clean_listbox.pack(fill=tk.BOTH, expand=True, pady=5)

        right_frame = tk.Frame(bottom_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        tk.Label(right_frame, text="📢 اعلام نتایج نهایی:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
        self.announcement_text = scrolledtext.ScrolledText(right_frame, height=6, width=45, bg="lightyellow", font=("Arial", 9))
        self.announcement_text.pack(fill=tk.BOTH, expand=True, pady=5)

        self.status_label = tk.Label(self.root, text="وضعیت: آماده", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status_label.pack(side=tk.BOTTOM, fill=tk.X)

    def update_progress(self, current, total):
        if total > 0:
            percent = (current / total) * 100
            self.progress['value'] = percent
            self.percent_label.config(text=f"{int(percent)}%")
        self.root.update_idletasks()

    def add_announcement(self, title, message, is_error=False):
        timestamp = datetime.now().strftime("%H:%M:%S")
        if is_error:
            self.announcement_text.insert(tk.END, f"[{timestamp}] ❌ {title}\n", "error")
            self.announcement_text.tag_config("error", foreground="red")
        else:
            self.announcement_text.insert(tk.END, f"[{timestamp}] ✅ {title}\n", "success")
            self.announcement_text.tag_config("success", foreground="green")
        self.announcement_text.insert(tk.END, f"   {message}\n")
        self.announcement_text.insert(tk.END, "-" * 55 + "\n")
        self.announcement_text.see(tk.END)

    def reset_all(self):
        if self.is_checking:
            self.is_checking = False
        self.ip_list = []
        self.clean_ips = []
        self.is_checking = False
        self.result_text.delete(1.0, tk.END)
        self.clean_listbox.delete(0, tk.END)
        self.announcement_text.delete(1.0, tk.END)
        self.update_progress(0, 100)
        self.progress['value'] = 0
        self.result_text.insert(tk.END, "🔄 همه چیز پاک شد!\n", "green")
        self.add_announcement("بازنشانی کامل", "تمام داده‌ها پاک شد.")
        self.status_label.config(text="وضعیت: ✅ پاک شد")

    def load_ip_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("Text files", "*.txt")])
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                self.ip_list = [line.strip() for line in lines if line.strip()]
                self.result_text.delete(1.0, tk.END)
                self.result_text.insert(tk.END, f"✅ بارگذاری {len(self.ip_list)} آی‌پی:\n")
                for ip in self.ip_list[:20]:
                    self.result_text.insert(tk.END, f"{ip}\n")
                if len(self.ip_list) > 20:
                    self.result_text.insert(tk.END, f"... و {len(self.ip_list)-20} آی‌پی دیگر\n")
                self.status_label.config(text=f"وضعیت: {len(self.ip_list)} آی‌پی بارگذاری شد")
                self.add_announcement("بارگذاری فایل", f"{len(self.ip_list)} آی‌پی از فایل بارگذاری شد.")
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در خواندن فایل:\n{e}")

    def ping_ip(self, ip):
        try:
            param = '-n' if os.name == 'nt' else '-c'
            timeout = '-w' if os.name == 'nt' else '-W'
            command = ['ping', param, '1', timeout, '2', ip]
            result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=3)
            return result.returncode == 0
        except:
            return False

    def check_single_ip(self, ip, index, total):
        status = self.ping_ip(ip)
        color = "green" if status else "red"
        symbol = "✓" if status else "✗"
        self.result_text.insert(tk.END, f"{symbol} {ip} : {'پاسخ دارد' if status else 'پاسخی نیست'}\n", color)
        self.result_text.see(tk.END)
        self.update_progress(index + 1, total)
        return status

    def start_check_ips(self):
        if not self.ip_list:
            messagebox.showwarning("اخطار", "لطفا ابتدا فایل IPها را بارگذاری کنید.")
            return
        if self.is_checking:
            return

        self.is_checking = True
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, "🟢 شروع بررسی IPها...\n\n")
        self.update_progress(0, len(self.ip_list))

        def run_checks():
            successful = 0
            failed = 0
            for idx, ip in enumerate(self.ip_list):
                if not self.is_checking:
                    break
                if self.check_single_ip(ip, idx, len(self.ip_list)):
                    successful += 1
                else:
                    failed += 1
            self.is_checking = False
            self.status_label.config(text="وضعیت: بررسی کامل شد")
            self.result_text.insert(tk.END, f"\n✅ بررسی پایان: {successful} پاسخگو - {failed} بدون پاسخ\n")
            self.add_announcement("پایان بررسی IPها", f"{successful} آی‌پی پاسخگو از {len(self.ip_list)} آی‌پی")
            self.update_progress(len(self.ip_list), len(self.ip_list))

        threading.Thread(target=run_checks, daemon=True).start()

    # =============== روش‌های پیشرفته جستجوی IP تمیز از منابع متعدد ===============

    def fetch_from_proxy_lists(self):
        """روش 1: دریافت از لیست‌های عمومی پروکسی"""
        proxy_sources = [
            "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt",
            "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/socks4.txt",
            "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/socks5.txt",
            "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/http.txt",
            "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/socks4.txt",
            "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/socks5.txt",
            "https://raw.githubusercontent.com/hookzof/socks5_list/master/proxy.txt",
            "https://raw.githubusercontent.com/clarketm/Proxy-List/master/proxy-list.txt",
            "https://raw.githubusercontent.com/mmpx12/proxy-list/master/http.txt",
            "https://raw.githubusercontent.com/mmpx12/proxy-list/master/socks4.txt",
            "https://raw.githubusercontent.com/mmpx12/proxy-list/master/socks5.txt",
        ]
        
        all_proxies = set()
        self.result_text.insert(tk.END, "📡 مرحله 1: دریافت از لیست‌های عمومی پروکسی...\n", "blue")
        
        for idx, url in enumerate(proxy_sources):
            try:
                self.status_label.config(text=f"در حال دریافت: {url.split('/')[-1]}")
                self.update_progress(idx, len(proxy_sources))
                response = requests.get(url, timeout=10)
                if response.status_code == 200:
                    for line in response.text.splitlines():
                        line = line.strip()
                        if line and not line.startswith('#'):
                            # استخراج IP از فرمت‌های مختلف
                            if ':' in line:
                                ip_part = line.split(':')[0]
                                if self.is_valid_ip(ip_part):
                                    all_proxies.add(ip_part)
                time.sleep(0.5)
            except Exception as e:
                self.result_text.insert(tk.END, f"   ⚠ خطا در دریافت {url}: {str(e)[:50]}\n", "red")
        
        self.result_text.insert(tk.END, f"   ✅ دریافت {len(all_proxies)} IP از لیست‌های عمومی\n\n", "green")
        return list(all_proxies)

    def fetch_from_geonode_api(self):
        """روش 2: دریافت از API Geonode"""
        self.result_text.insert(tk.END, "📡 مرحله 2: دریافت از Geonode API...\n", "blue")
        proxies = []
        try:
            url = "https://proxylist.geonode.com/api/proxy-list?limit=200&page=1&sort_by=lastChecked&sort_type=desc"
            response = requests.get(url, timeout=15)
            if response.status_code == 200:
                data = response.json()
                for item in data.get('data', []):
                    ip = item.get('ip')
                    if ip and self.is_valid_ip(ip):
                        proxies.append(ip)
            self.result_text.insert(tk.END, f"   ✅ دریافت {len(proxies)} IP از Geonode\n\n", "green")
        except Exception as e:
            self.result_text.insert(tk.END, f"   ⚠ خطا: {str(e)[:50]}\n\n", "red")
        return proxies

    def fetch_from_proxyscrape(self):
        """روش 3: دریافت از ProxyScrape"""
        self.result_text.insert(tk.END, "📡 مرحله 3: دریافت از ProxyScrape...\n", "blue")
        proxies = []
        urls = [
            "https://api.proxyscrape.com/v2/?request=displayproxies&protocol=http&timeout=10000&country=all&ssl=all&anonymity=all",
            "https://api.proxyscrape.com/v2/?request=displayproxies&protocol=socks4&timeout=10000&country=all",
            "https://api.proxyscrape.com/v2/?request=displayproxies&protocol=socks5&timeout=10000&country=all",
        ]
        for url in urls:
            try:
                response = requests.get(url, timeout=10)
                if response.status_code == 200:
                    for line in response.text.splitlines():
                        line = line.strip()
                        if ':' in line:
                            ip = line.split(':')[0]
                            if self.is_valid_ip(ip):
                                proxies.append(ip)
                time.sleep(0.5)
            except Exception as e:
                continue
        proxies = list(set(proxies))
        self.result_text.insert(tk.END, f"   ✅ دریافت {len(proxies)} IP از ProxyScrape\n\n", "green")
        return proxies

    def fetch_from_free_proxy_list(self):
        """روش 4: اسکرپ از free-proxy-list.net"""
        self.result_text.insert(tk.END, "📡 مرحله 4: دریافت از free-proxy-list.net...\n", "blue")
        proxies = []
        try:
            from bs4 import BeautifulSoup
            url = "https://free-proxy-list.net/"
            response = requests.get(url, timeout=15, headers={'User-Agent': 'Mozilla/5.0'})
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                table = soup.find('table')
                if table:
                    rows = table.find_all('tr')[1:]  # Skip header
                    for row in rows[:100]:  # محدود به 100 تا
                        cols = row.find_all('td')
                        if len(cols) >= 2:
                            ip = cols[0].text.strip()
                            if self.is_valid_ip(ip):
                                proxies.append(ip)
            self.result_text.insert(tk.END, f"   ✅ دریافت {len(proxies)} IP از free-proxy-list\n\n", "green")
        except Exception as e:
            self.result_text.insert(tk.END, f"   ⚠ خطا: {str(e)[:50]}\n\n", "red")
        return proxies

    def is_valid_ip(self, ip):
        """بررسی اعتبار IP"""
        parts = ip.split('.')
        if len(parts) != 4:
            return False
        try:
            for part in parts:
                if not 0 <= int(part) <= 255:
                    return False
            return True
        except:
            return False

    def check_and_add_clean_ip(self, ip):
        """بررسی یک IP و در صورت پاسخگویی اضافه کردن به لیست تمیز"""
        if self.ping_ip(ip):
            if ip not in self.clean_ips:
                self.clean_ips.append(ip)
                self.clean_listbox.insert(tk.END, ip)
                self.result_text.insert(tk.END, f"   ✓ تمیز: {ip}\n", "green")
                return True
        return False

    def start_advanced_search(self):
        """جستجوی پیشرفته از تمام منابع اینترنت"""
        if self.is_checking:
            messagebox.showinfo("اطلاع", "لطفا صبر کنید تا عملیات فعلی تمام شود.")
            return

        def advanced_search():
            self.is_checking = True
            self.result_text.insert(tk.END, "\n" + "="*70 + "\n")
            self.result_text.insert(tk.END, "🌍 جستجوی پیشرفته IPهای تمیز از تمام منابع اینترنت\n", "blue")
            self.result_text.insert(tk.END, "="*70 + "\n\n")
            
            all_candidate_ips = []
            
            # روش 1: لیست‌های عمومی
            all_candidate_ips.extend(self.fetch_from_proxy_lists())
            
            # روش 2: Geonode API
            all_candidate_ips.extend(self.fetch_from_geonode_api())
            
            # روش 3: ProxyScrape
            all_candidate_ips.extend(self.fetch_from_proxyscrape())
            
            # روش 4: free-proxy-list
            all_candidate_ips.extend(self.fetch_from_free_proxy_list())
            
            # حذف تکراری‌ها
            unique_ips = list(set(all_candidate_ips))
            self.result_text.insert(tk.END, f"\n📊 جمعاً {len(unique_ips)} IP منحصر به فرد از منابع مختلف جمع‌آوری شد.\n", "blue")
            self.result_text.insert(tk.END, "🔄 در حال بررسی و تست IPها (این عملیات ممکن است چند دقیقه طول بکشد)...\n\n")
            
            # تست IPها
            found_count = 0
            total = len(unique_ips)
            
            for idx, ip in enumerate(unique_ips[:300]):  # محدود به 300 تا برای سرعت
                if not self.is_checking:
                    break
                self.status_label.config(text=f"در حال تست {ip} ({idx+1}/{min(total,300)})")
                self.update_progress(idx + 1, min(total, 300))
                
                if self.ping_ip(ip):
                    if ip not in self.clean_ips:
                        self.clean_ips.append(ip)
                        self.clean_listbox.insert(tk.END, ip)
                        self.result_text.insert(tk.END, f"   ✅ تمیز یافت شد: {ip}\n", "green")
                        found_count += 1
            
            self.is_checking = False
            self.status_label.config(text=f"وضعیت: جستجو کامل شد - {found_count} IP تمیز جدید")
            self.result_text.insert(tk.END, f"\n🎉 جستجو به پایان رسید! {found_count} IP تمیز جدید پیدا شد.\n", "green")
            self.add_announcement("پایان جستجوی پیشرفته", f"{found_count} IP تمیز از منابع متعدد اینترنت پیدا شد.")
            self.update_progress(0, 100)

        threading.Thread(target=advanced_search, daemon=True).start()

    def save_clean_ips(self):
        if not self.clean_ips:
            messagebox.showwarning("اخطار", "لیست IPهای تمیز خالی است.")
            return
        file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if file_path:
            with open(file_path, 'w', encoding='utf-8') as f:
                for ip in self.clean_ips:
                    f.write(ip + "\n")
            messagebox.showinfo("ذخیره شد", f"{len(self.clean_ips)} IP تمیز در فایل ذخیره شد.")
            self.add_announcement("ذخیره IPهای تمیز", f"{len(self.clean_ips)} IP در فایل ذخیره شد.")

if __name__ == "__main__":
    root = tk.Tk()
    app = IPCheckerApp(root)
    root.mainloop()