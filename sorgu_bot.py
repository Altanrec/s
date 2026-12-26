import os
import discord
from discord.ext import commands
import requests
import asyncio

# =========================================================
# KONFİGÜRASYON
# =========================================================
# Bot Token'ınızı buraya girin
BOT_TOKEN = os.getenv "MTU4NDUxNzI0OTE2OTg5MTM3MA.GBsWKg.D22unVafrwLcdXx8y6NEIKdxdoczfBmq0AzDc0" 
# API Sorgu Adresiniz
API_BASE_URL = "https://ony.demankaresatman.workers.dev/?id="
# Komut Prefix'i (Kullanıcılar !sorgu diye yazacak)
COMMAND_PREFIX = "!" 
# =========================================================

# Intents (Botun hangi olayları dinleyeceğini belirtir)
intents = discord.Intents.default()
intents.message_content = True # Komutları okumak için zorunlu

# Botun başlangıcını tanımlama
bot = commands.Bot(command_prefix=COMMAND_PREFIX, intents=intents)

@bot.event
async def on_ready():
    """
    Bot Discord'a başarılı bir şekilde bağlandığında çalışır.
    """
    print('=================================================')
    print(f'✅ BAŞARILI BAĞLANTI: Bot olarak giriş yapıldı: {bot.user.name} ({bot.user.id})')
    print('=================================================')
    # Botun çevrimiçi olduğunu belirten bir durum (status) ayarlanabilir
    await bot.change_presence(activity=discord.Game(name=f"{COMMAND_PREFIX}sorgu Kullan"))

@bot.command(name='sorgu')
async def sorgu_yap(ctx, user_id: int):
    """
    Bu komut, girilen User ID'sini alıp API üzerinden sorgu yapar.
    Kullanım Örneği: !sorgu 123456789012345
    """
    print(f"[{ctx.guild.name}] Sorgu Komutu Alındı. Sorgulanacak ID: {user_id}")

    # API URL'sini oluşturma
    target_id_str = str(user_id)
    api_url = f"{API_BASE_URL}{target_id_str}"

    try:
        # 1. API'ye GET isteği gönderiliyor
        response = requests.get(api_url, timeout=10) # Timeout eklenmesi iyi bir uygulamadır

        # HTTP durum kodunu kontrol et (200 OK ise devam et)
        response.raise_for_status() 

        # 2. Yanıt JSON olarak çözümleniyor
        data = response.json()

        # 3. Sonuçları kullanıcıya düzenli bir şekilde gönderme
        if data:
            # API'den gelen veriyi dinamik olarak biçimlendiriyoruz.
            # API'nizin ne döndürdüğüne bağlı olarak bu kısım değişmelidir.
            sonuc_metni = f"🔍 **Sorgu Sonucu (ID: {user_id})**:\n"

            # Eğer API'den gelen veri bir sözlük ise (dictionary)
            if isinstance(data, dict):
                for key, value in data.items():
                    # Key'i daha okunaklı hale getiriyoruz
                    display_key = key.replace('_', ' ').title()
                    sonuc_metni += f"➡️ **{display_key}**: {value}\n"
            else:
                 # Eğer API'den beklenen JSON bir liste veya basit bir değer ise
                 sonuc_metni += f"✅ API'den gelen ham veri:\n```json\n{data}\n```"

            await ctx.send(sonuc_metni)
            print(f"-> {ctx.author.name} kullanıcısına başarıyla gönderildi.")

        else:
            await ctx.send(f"⚠️ API'den ID {user_id} için geçerli bir veri gelmedi.")

    except requests.exceptions.HTTPError as e:
        # API'den 4xx (Client Error) veya 5xx (Server Error) gelmesi
        await ctx.send(f"❌ **API Hatası:** API'den bir hata kodu alındı. Detay: {e.response.status_code} - {e.response.text[:50]}...")
    except requests.exceptions.ConnectionError:
        # İnternet, URL veya sunucu ulaşılabilirliği sorunu
        await ctx.send("❌ **Bağlantı Hatası:** API sunucusuyla iletişim kurulamıyor. İnternet veya API URL'sini kontrol edin.")
    except requests.exceptions.Timeout:
        # İstek zaman aşımına uğradı
        await ctx.send("❌ **Zaman Aşımı:** API'den yanıt gelmesi çok uzun sürdü.")
    except requests.exceptions.RequestException as e:
        # Yukarıdakilerin dışındaki tüm istek hataları
        await ctx.send(f"❌ **Beklenmedik İstek Hatası:** Sorgu sırasında bir sorun oluştu: {e}")
    except Exception as e:
        # Kodun diğer kısımlarındaki (parse, vb.) hatalar
        await ctx.send(f"💥 **GENEL HATA:** Botun iç yapısında bir hata oluştu: {e}")

# =========================================================
# BOTU ÇALIŞTIRMA
# =========================================================
if __name__ == "__main__":
    if BOT_TOKEN == "SENIN_DISCORD_BOT_TOKEN_BURAYA":
        print("!!! DİKKAT: Lütfen BOT_TOKEN değişkenini gerçek token ile değiştiriniz. !!!")
    else:
        try:
            bot.run(BOT_TOKEN)
        except discord.errors.LoginFailure:
            print("\n**************************************************************")
            print("🔥 KRİTİK HATA: Token'ınız hatalı! Lütfen BOT_TOKEN'ı kontrol edin.")
            print("**************************************************************")
        except Exception as e:
             print(f"\n!!! OTURUM BAŞLATMA HATASI: {e} !!!")