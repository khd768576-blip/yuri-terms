# -*- coding: utf-8 -*-
"""Adds / refreshes the Premium section (countdown, free vs Premium, prices), the hero pill, menu link and FAQ on the 9 homepages.
   Also the number of mock tests (115 = 90 JLPT + 25 JFT) with a short "from the next update" note; add --live once v112 can be downloaded to drop that note.
   python3 tools/premium.py [--live] [--at 2027-01-20T10:00:00+09:00]   no --at = month only, no running clock. Run again any time: it replaces its own blocks."""
import re, json, sys, glob
AT = sys.argv[sys.argv.index('--at') + 1] if '--at' in sys.argv else ''
SOON = '2027-01'
K = ['np','ze','zh','zl','zu','zd','zhh','zm','zs','zsoon','znow','zf','r1','r2','r3','r4','r5','r6','r7','r8','r9','x4','x5','x6','x7','x9','ya','yu','yn','p1m','p3m','p1y','plaunch','plaunch2','pj','pjs','znote','q8','a8']
X = {'zfree':['Stays free','계속 무료','Vẫn miễn phí','Tetap gratis','ยังเรียนฟรี','Libre pa rin','依然免費','ဆက်ပြီး အခမဲ့','निःशुल्क नै रहन्छ'],
 'zkq':['Kanji quiz','한자 문제','Bài tập Kanji','Kuis Kanji','แบบฝึกคันจิ','Kanji quiz','漢字題','ခန်းဂျိ ပဟေဠိ','कान्जी क्विज'],
 'zcs':['Coming soon','곧 시작해요','Sắp ra mắt','Segera hadir','เร็ว ๆ นี้','Malapit na','即將推出','မကြာမီ စတင်ပါမယ်','छिट्टै सुरु हुँदै'],
 'o1':['Launch price · first month only','출시 기념가 · 첫 한 달만','Giá ra mắt · chỉ trong tháng đầu','Harga peluncuran · hanya bulan pertama','ราคาเปิดตัว · เฉพาะเดือนแรก','Launch price · unang buwan lang','上市紀念價・只限第一個月','မိတ်ဆက်ဈေး · ပထမတစ်လသာ','सुरुवाती मूल्य · पहिलो महिना मात्र'],
 'o2':['1 year of everything','1년 동안 전부','Trọn bộ trong 1 năm','Semua isi selama 1 tahun','ใช้ได้ทุกอย่างตลอด 1 ปี','Lahat, sa loob ng 1 taon','1 年全部開放','1 နှစ်လုံး အားလုံး သုံးနိုင်','1 वर्षसम्म सबै कुरा'],
 'o3':['A thank-you price for those who join us from the start.','처음부터 함께해 주시는 분들께 드리는 감사 가격이에요.','Giá cảm ơn dành cho những người đồng hành ngay từ đầu.','Harga terima kasih untuk Anda yang bergabung sejak awal.','ราคาขอบคุณสำหรับผู้ที่ร่วมเดินทางกับเราตั้งแต่แรก','Presyong pasasalamat para sa mga kasama namin mula sa simula.','感謝從一開始就支持我們的你，特別準備的價格。','အစကတည်းက အတူရှိပေးသူများအတွက် ကျေးဇူးတင်ဈေး ဖြစ်ပါတယ်။','सुरुदेखि साथ दिनुहुनेलाई धन्यवादस्वरूप दिइएको मूल्य हो।'],
 'o4':['Save {0}','{0} 절약','Tiết kiệm {0}','Hemat {0}','ประหยัด {0}','Makatipid ng {0}','省 {0}','{0} သက်သာ','{0} बचत'],
 'o5':['Paying monthly for a year would cost {0}.','1개월 요금제로 1년을 쓰면 {0}이에요.','Nếu trả theo tháng, 1 năm sẽ hết {0}.','Jika bayar bulanan, setahun menjadi {0}.','ถ้าจ่ายรายเดือนครบ 1 ปีจะเป็น {0}','Kung buwanan, {0} ang aabutin sa isang taon.','若以月付方案使用一年，需要 {0}。','လစဉ် ပေးချေရင် 1 နှစ်အတွက် {0} ကုန်ကျပါမယ်။','महिनैपिच्छे तिर्दा 1 वर्षमा {0} लाग्छ।'],
 'o6':['After the first month the price is {0}. Renewals after your first year are also {0}.','한 달이 지나면 {0}에 판매해요. 다음 해 갱신 가격도 {0}이에요.','Sau tháng đầu, giá là {0}. Từ năm thứ hai cũng gia hạn với giá {0}.','Setelah bulan pertama, harganya {0}. Perpanjangan tahun berikutnya juga {0}.','หลังเดือนแรก ราคาจะเป็น {0} และการต่ออายุปีถัดไปก็เป็น {0} เช่นกัน','Pagkatapos ng unang buwan, {0} na ang presyo. {0} rin ang renewal sa susunod na taon.','第一個月過後，價格為 {0}。隔年續訂也是 {0}。','ပထမတစ်လ ကျော်ရင် ဈေးနှုန်းက {0} ဖြစ်ပါမယ်။ နောက်နှစ် သက်တမ်းတိုးဈေးလည်း {0} ပါ။','पहिलो महिनापछि मूल्य {0} हुन्छ। अर्को वर्षको नवीकरण पनि {0} नै हो।'],
 'zday':['days to go','일 남음','ngày nữa','hari lagi','วัน','araw na lang','天','ရက် ကျန်','दिन बाँकी']}
MON = {'my':'ဇန်နဝါရီ ဖေဖော်ဝါရီ မတ် ဧပြီ မေ ဇွန် ဇူလိုင် ဩဂုတ် စက်တင်ဘာ အောက်တိုဘာ နိုဝင်ဘာ ဒီဇင်ဘာ'.split(),'ne':'जनवरी फेब्रुअरी मार्च अप्रिल मे जुन जुलाई अगस्ट सेप्टेम्बर अक्टोबर नोभेम्बर डिसेम्बर'.split()}
T = {
'en':['Premium','Yuri Premium','Keep learning for free. Go all the way with Premium.','Word, kanji and grammar lessons and every conversation stay free. Premium opens every mock test and textbook, with no ads.','Until Premium starts','days','hrs','min','sec','Starting {0}','Premium is available in the app','Free','Word, kanji and grammar lessons (N5–N1)','All conversations','Automatic review','JLPT mock tests','JFT-Basic mock tests','Textbooks','Weak-point training','Hearts','Ads','1 per level','1 test','Unit 1','First time free','With ads','All','Unlimited','None','1 month','3 months','1 year','{0} during the first month after launch','Renews at the regular price after the first year.','JFT Pass · 3 months','For JFT-Basic only: every JFT mock test, no ads. One payment, no automatic renewal.','You pay through Google Play. Monthly, 3-month and yearly plans renew automatically until you cancel, and you can cancel anytime in Google Play. Prices differ by country; Google Play shows the exact price before you pay.','Will the app stop being free?','No. Word, kanji and grammar lessons from N5 to N1, every conversation and automatic review stay free, with ads. You also keep one free JLPT mock test per level, one JFT-Basic mock test and Unit 1 of every textbook. Your study records stay as they are.'],
'ko':['Premium','Yuri Premium','무료로 계속 배우고, Premium으로 끝까지','단어·한자·문법 학습과 모든 회화는 계속 무료예요. Premium은 모든 모의고사와 교재를 광고 없이 열어 줘요.','Premium 시작까지','일','시간','분','초','{0} 시작 예정','앱에서 Premium을 이용할 수 있어요','무료','단어·한자·문법 학습 (N5~N1)','모든 회화','자동 복습','JLPT 모의고사','JFT-Basic 모의고사','교재','약점 맞춤 훈련','하트','광고','레벨마다 1회','1회','1과','첫 1번 무료','있음','전부','무제한','없음','1개월','3개월','1년','출시 후 한 달 동안 {0}','다음 해부터는 정가로 갱신돼요.','JFT Pass · 3개월','JFT-Basic만 준비한다면: JFT 모의고사 전 회차, 광고 없음. 한 번만 결제하고 자동 갱신은 없어요.','결제는 Google Play로 해요. 1개월·3개월·1년 요금제는 해지하기 전까지 자동으로 갱신되고, Google Play에서 언제든 해지할 수 있어요. 가격은 나라마다 다르며, 정확한 금액은 결제 전에 Google Play 화면에 나와요.','이제 무료로 못 쓰나요?','아니요. N5부터 N1까지 단어·한자·문법 학습과 모든 회화, 자동 복습은 광고와 함께 계속 무료예요. JLPT 모의고사는 레벨마다 1회, JFT-Basic 모의고사 1회, 모든 교재의 1과도 무료예요. 지금까지의 학습 기록도 그대로 남아요.'],
'vi':['Premium','Yuri Premium','Học miễn phí như trước. Đi đến cùng với Premium.','Bài học từ vựng, kanji, ngữ pháp và mọi bài hội thoại vẫn miễn phí. Premium mở toàn bộ đề thi thử và giáo trình, không quảng cáo.','Đến khi Premium bắt đầu','ngày','giờ','phút','giây','Bắt đầu từ {0}','Premium đã có trong ứng dụng','Miễn phí','Bài học từ vựng, kanji, ngữ pháp (N5–N1)','Mọi bài hội thoại','Ôn tập tự động','Đề thi thử JLPT','Đề thi thử JFT-Basic','Giáo trình','Luyện điểm yếu','Tim','Quảng cáo','1 đề mỗi cấp','1 đề','Bài 1','Miễn phí lần đầu','Có','Tất cả','Không giới hạn','Không','1 tháng','3 tháng','1 năm','{0} trong tháng đầu sau khi ra mắt','Từ năm sau gia hạn theo giá thường.','JFT Pass · 3 tháng','Dành riêng cho JFT-Basic: toàn bộ đề thi thử JFT, không quảng cáo. Trả một lần, không tự động gia hạn.','Thanh toán qua Google Play. Gói 1 tháng, 3 tháng và 1 năm tự động gia hạn cho đến khi bạn hủy; bạn có thể hủy bất cứ lúc nào trên Google Play. Giá khác nhau theo quốc gia; Google Play hiển thị giá chính xác trước khi bạn thanh toán.','Ứng dụng sẽ không còn miễn phí nữa à?','Không phải vậy. Bài học từ vựng, kanji, ngữ pháp từ N5 đến N1, mọi bài hội thoại và ôn tập tự động vẫn miễn phí, có quảng cáo. Bạn vẫn có 1 đề thi thử JLPT cho mỗi cấp, 1 đề JFT-Basic và Bài 1 của mọi giáo trình. Lịch sử học của bạn được giữ nguyên.'],
'id':['Premium','Yuri Premium','Belajar tetap gratis. Tuntaskan dengan Premium.','Pelajaran kosakata, kanji, tata bahasa, dan semua percakapan tetap gratis. Premium membuka semua simulasi ujian dan buku, tanpa iklan.','Menuju dimulainya Premium','hari','jam','menit','detik','Mulai {0}','Premium sudah tersedia di aplikasi','Gratis','Pelajaran kosakata, kanji, tata bahasa (N5–N1)','Semua percakapan','Ulasan otomatis','Simulasi ujian JLPT','Simulasi ujian JFT-Basic','Buku','Latihan titik lemah','Nyawa','Iklan','1 per level','1 simulasi','Bab 1','Pertama kali gratis','Ada','Semua','Tanpa batas','Tidak ada','1 bulan','3 bulan','1 tahun','{0} selama bulan pertama sejak peluncuran','Mulai tahun berikutnya diperpanjang dengan harga normal.','JFT Pass · 3 bulan','Khusus JFT-Basic: semua simulasi ujian JFT, tanpa iklan. Bayar sekali, tidak diperpanjang otomatis.','Pembayaran lewat Google Play. Paket 1 bulan, 3 bulan, dan 1 tahun diperpanjang otomatis sampai Anda membatalkannya, dan bisa dibatalkan kapan saja di Google Play. Harga berbeda di tiap negara; Google Play menampilkan harga pastinya sebelum Anda membayar.','Apakah aplikasinya tidak gratis lagi?','Tetap gratis. Pelajaran kosakata, kanji, dan tata bahasa dari N5 sampai N1, semua percakapan, dan ulasan otomatis tetap gratis dengan iklan. Anda juga mendapat 1 simulasi ujian JLPT per level, 1 simulasi JFT-Basic, dan Bab 1 dari setiap buku. Catatan belajar Anda tidak berubah.'],
'th':['Premium','Yuri Premium','เรียนฟรีต่อไป และไปให้สุดกับ Premium','บทเรียนคำศัพท์ คันจิ ไวยากรณ์ และบทสนทนาทั้งหมดยังเรียนได้ฟรี\nPremium เปิดข้อสอบจำลองและตำราทั้งหมด โดยไม่มีโฆษณา','เหลือเวลาก่อน Premium เริ่ม','วัน','ชั่วโมง','นาที','วินาที','เริ่ม{0}','ใช้ Premium ได้แล้วในแอป','ฟรี','บทเรียนคำศัพท์ คันจิ ไวยากรณ์ (N5–N1)','บทสนทนาทั้งหมด','ทบทวนอัตโนมัติ','ข้อสอบจำลอง JLPT','ข้อสอบจำลอง JFT-Basic','ตำรา','ฝึกจุดอ่อน','หัวใจ','โฆษณา','ระดับละ 1 ชุด','1 ชุด','บทที่ 1','ครั้งแรกฟรี','มี','ทั้งหมด','ไม่จำกัด','ไม่มี','1 เดือน','3 เดือน','1 ปี','{0} ในช่วงเดือนแรกหลังเปิดตัว','ปีถัดไปต่ออายุในราคาปกติ','JFT Pass · 3 เดือน','สำหรับผู้เตรียมสอบ JFT-Basic โดยเฉพาะ: ข้อสอบจำลอง JFT ครบทุกชุด ไม่มีโฆษณา จ่ายครั้งเดียว ไม่ต่ออายุอัตโนมัติ','ชำระเงินผ่าน Google Play แพ็กเกจ 1 เดือน 3 เดือน และ 1 ปีจะต่ออายุอัตโนมัติจนกว่าจะยกเลิก และยกเลิกได้ทุกเมื่อใน Google Play\nราคาแตกต่างกันในแต่ละประเทศ Google Play จะแสดงราคาที่แน่นอนก่อนชำระเงิน','แอปจะไม่ฟรีแล้วหรือ','ยังฟรีอยู่ บทเรียนคำศัพท์ คันจิ และไวยากรณ์ตั้งแต่ N5 ถึง N1 บทสนทนาทั้งหมด และการทบทวนอัตโนมัติยังเรียนได้ฟรีโดยมีโฆษณา\nนอกจากนี้ยังทำข้อสอบจำลอง JLPT ได้ระดับละ 1 ชุด JFT-Basic 1 ชุด และเรียนบทที่ 1 ของตำราทุกเล่มได้ฟรี\nบันทึกการเรียนที่ผ่านมายังอยู่เหมือนเดิม'],
'tl':['Premium','Yuri Premium','Libre pa ring matuto. Sagarin sa Premium.','Libre pa rin ang mga aralin sa bokabularyo, kanji at gramatika at ang lahat ng usapan. Binubuksan ng Premium ang lahat ng mock test at aklat, nang walang ads.','Bago magsimula ang Premium','araw','oras','min','seg','Magsisimula sa {0}','Puwede nang gamitin ang Premium sa app','Libre','Mga aralin sa bokabularyo, kanji, gramatika (N5–N1)','Lahat ng usapan','Awtomatikong balik-aral','JLPT mock test','JFT-Basic mock test','Mga aklat','Pagsasanay sa mahihinang bahagi','Puso','Ads','1 bawat level','1 test','Aralin 1','Libre sa unang beses','Mayroon','Lahat','Walang limitasyon','Wala','1 buwan','3 buwan','1 taon','{0} sa unang buwan pagkatapos ng paglulunsad','Sa susunod na taon, regular na presyo na ang renewal.','JFT Pass · 3 buwan','Para sa JFT-Basic lang: lahat ng JFT mock test, walang ads. Isang beses lang magbabayad, walang awtomatikong renewal.','Sa Google Play ang bayad. Awtomatikong nare-renew ang 1 buwan, 3 buwan at 1 taong plan hanggang kanselahin mo, at puwede itong kanselahin anumang oras sa Google Play. Iba-iba ang presyo sa bawat bansa; ipapakita ng Google Play ang eksaktong presyo bago ka magbayad.','Hindi na ba libre ang app?','Libre pa rin. Libre, na may ads, ang mga aralin sa bokabularyo, kanji at gramatika mula N5 hanggang N1, ang lahat ng usapan at ang awtomatikong balik-aral. Libre rin ang 1 JLPT mock test bawat level, 1 JFT-Basic mock test at ang Aralin 1 ng bawat aklat. Mananatili ang lahat ng tala ng pag-aaral mo.'],
'zt':['Premium','Yuri Premium','繼續免費學習，用 Premium 一路學到底','單字、漢字、文法課程和所有會話依然免費。Premium 開放全部模擬考和課本，而且沒有廣告。','距離 Premium 開始','天','時','分','秒','預計 {0} 開始','App 內已可使用 Premium','免費','單字、漢字、文法課程（N5～N1）','所有會話','自動複習','JLPT 模擬考','JFT-Basic 模擬考','課本','弱點加強訓練','愛心','廣告','每級 1 回','1 回','第 1 課','第一次免費','有','全部','無限','無','1 個月','3 個月','1 年','上線後第一個月 {0}','隔年起以原價續訂。','JFT Pass・3 個月','只準備 JFT-Basic 的人：JFT 模擬考全部開放，沒有廣告。只付款一次，不會自動續訂。','透過 Google Play 付款。1 個月、3 個月和 1 年方案會自動續訂，直到你取消為止，可以隨時在 Google Play 取消。價格依國家而異，付款前 Google Play 會顯示確切金額。','App 之後就不能免費使用了嗎？','可以繼續免費使用。N5 到 N1 的單字、漢字、文法課程，所有會話和自動複習都免費（有廣告）。每級 1 回 JLPT 模擬考、1 回 JFT-Basic 模擬考和每本課本的第 1 課也免費。目前的學習紀錄會原樣保留。'],
'my':['Premium','Yuri Premium','အခမဲ့ ဆက်လေ့လာပါ။ Premium နဲ့ အဆုံးထိ သွားပါ။','စကားလုံး၊ ခန်းဂျိ၊ သဒ္ဒါ သင်ခန်းစာတွေနဲ့ စကားပြောအားလုံးက ဆက်ပြီး အခမဲ့ပါ။ Premium က စမ်းသပ်စာမေးပွဲနဲ့ စာအုပ်အားလုံးကို ကြော်ငြာမပါဘဲ ဖွင့်ပေးပါတယ်။','Premium စတင်ဖို့ ကျန်ချိန်','ရက်','နာရီ','မိနစ်','စက္ကန့်','{0}မှာ စတင်ပါမယ်','အက်ပ်ထဲမှာ Premium ကို သုံးနိုင်ပါပြီ','အခမဲ့','စကားလုံး၊ ခန်းဂျိ၊ သဒ္ဒါ သင်ခန်းစာ (N5–N1)','စကားပြောအားလုံး','အလိုအလျောက် ပြန်လေ့ကျင့်ခြင်း','JLPT စမ်းသပ်စာမေးပွဲ','JFT-Basic စမ်းသပ်စာမေးပွဲ','စာအုပ်','အားနည်းချက် လေ့ကျင့်ခန်း','အသည်း','ကြော်ငြာ','အဆင့်တစ်ခုကို 1 စုံ','1 စုံ','သင်ခန်းစာ 1','ပထမတစ်ကြိမ် အခမဲ့','ပါတယ်','အားလုံး','အကန့်အသတ်မရှိ','မပါ','1 လ','3 လ','1 နှစ်','စတင်ပြီး ပထမတစ်လအတွင်း {0}','နောက်နှစ်ကစပြီး ပုံမှန်ဈေးနဲ့ သက်တမ်းတိုးပါတယ်။','JFT Pass · 3 လ','JFT-Basic တစ်ခုတည်း ပြင်ဆင်သူများအတွက်- JFT စမ်းသပ်စာမေးပွဲ အားလုံး၊ ကြော်ငြာမပါ။ တစ်ကြိမ်သာ ပေးချေရပြီး အလိုအလျောက် သက်တမ်းမတိုးပါ။','Google Play မှတစ်ဆင့် ပေးချေရပါတယ်။ 1 လ၊ 3 လ၊ 1 နှစ် အစီအစဉ်တွေက ပယ်ဖျက်တဲ့အထိ အလိုအလျောက် သက်တမ်းတိုးပြီး Google Play မှာ အချိန်မရွေး ပယ်ဖျက်နိုင်ပါတယ်။ ဈေးနှုန်းက နိုင်ငံအလိုက် ကွာခြားပြီး အတိအကျ ဈေးနှုန်းကို မပေးချေခင် Google Play မှာ ပြပါတယ်။','အက်ပ်ကို အခမဲ့ သုံးလို့ မရတော့ဘူးလား။','ဆက်သုံးလို့ ရပါတယ်။ N5 ကနေ N1 အထိ စကားလုံး၊ ခန်းဂျိ၊ သဒ္ဒါ သင်ခန်းစာတွေ၊ စကားပြောအားလုံးနဲ့ အလိုအလျောက် ပြန်လေ့ကျင့်ခြင်းက ကြော်ငြာပါပြီး အခမဲ့ပါ။ အဆင့်တစ်ခုစီရဲ့ JLPT စမ်းသပ်စာမေးပွဲ 1 စုံ၊ JFT-Basic 1 စုံနဲ့ စာအုပ်တိုင်းရဲ့ သင်ခန်းစာ 1 လည်း အခမဲ့ပါ။ အခုထိ လေ့လာထားတဲ့ မှတ်တမ်းတွေ မပြောင်းလဲပါဘူး။'],
'ne':['Premium','Yuri Premium','निःशुल्क सिक्दै जानुहोस्। Premium सँग अन्तिमसम्म पुग्नुहोस्।','शब्द, कान्जी, व्याकरणका पाठ र सबै कुराकानी निःशुल्क नै रहन्छन्। Premium ले सबै नमुना परीक्षा र पुस्तक विज्ञापनबिना खोल्छ।','Premium सुरु हुन बाँकी','दिन','घण्टा','मिनेट','सेकेन्ड','{0}मा सुरु हुँदै','एपमा Premium उपलब्ध छ','निःशुल्क','शब्द, कान्जी, व्याकरणका पाठ (N5–N1)','सबै कुराकानी','स्वचालित पुनरावलोकन','JLPT नमुना परीक्षा','JFT-Basic नमुना परीक्षा','पुस्तक','कमजोर पक्ष अभ्यास','मुटु','विज्ञापन','हरेक तहमा 1 सेट','1 सेट','पाठ 1','पहिलो पटक निःशुल्क','छ','सबै','असीमित','छैन','1 महिना','3 महिना','1 वर्ष','सुरु भएपछिको पहिलो महिनामा {0}','अर्को वर्षदेखि नियमित मूल्यमा नवीकरण हुन्छ।','JFT Pass · 3 महिना','JFT-Basic मात्र तयारी गर्नेका लागि: सबै JFT नमुना परीक्षा, विज्ञापन छैन। एक पटक मात्र भुक्तानी, स्वतः नवीकरण हुँदैन।','भुक्तानी Google Play बाट हुन्छ। 1 महिना, 3 महिना र 1 वर्षका योजना रद्द नगरुन्जेल स्वतः नवीकरण हुन्छन्, र Google Play मा जुनसुकै बेला रद्द गर्न सकिन्छ। मूल्य देशअनुसार फरक हुन्छ; भुक्तानी गर्नुअघि Google Play ले ठ्याक्कै मूल्य देखाउँछ।','अब एप निःशुल्क चलाउन पाइँदैन?','पाइन्छ। N5 देखि N1 सम्म शब्द, कान्जी, व्याकरणका पाठ, सबै कुराकानी र स्वचालित पुनरावलोकन विज्ञापनसहित निःशुल्क नै रहन्छन्। हरेक तहको 1 सेट JLPT नमुना परीक्षा, 1 सेट JFT-Basic र हरेक पुस्तकको पाठ 1 पनि निःशुल्क छन्। अहिलेसम्मको सिकाइ अभिलेख जस्ताको तस्तै रहन्छ।'],
}
for l in T: T[l][K.index('r1')] = T[l][K.index('r1')].replace('N5–N1', 'N5\u2060–\u2060N1')
for l in T: assert len(T[l]) == len(K), (l, len(T[l]), len(K))
#        month        3 months      year          launch year   JFT Pass
P = {'en':['US$8.99','US$22.99','US$39.99','US$29.99','US$8.99'],'ko':['₩13,000','₩31,000','₩48,000','₩38,000','₩13,000'],'vi':['149.000 ₫','369.000 ₫','749.000 ₫','599.000 ₫','149.000 ₫'],
'id':['Rp79.000','Rp169.000','Rp299.000','Rp229.000','Rp89.000'],'th':['฿249','฿649','฿1,090','฿890','฿249'],'tl':['₱299','₱749','₱1,790','₱1,390','₱329'],'zt':['NT$290','NT$650','NT$1,090','NT$890','NT$290'],
'my':['US$2.99','US$6.99','US$19.99','US$14.99','US$3.99'],'ne':['US$2.99','US$6.99','US$19.99','US$14.99','US$3.99']}
SV = {'en':['US$10','US$107.88'],'ko':['₩10,000','₩156,000'],'vi':['150.000 ₫','1.788.000 ₫'],'id':['Rp70.000','Rp948.000'],'th':['฿200','฿2,988'],'tl':['₱400','₱3,588'],'zt':['NT$200','NT$3,480'],'my':['US$5','US$35.88'],'ne':['US$5','US$35.88']}
# check the two sums from the price table
for l in P:
    f = lambda x: float(re.sub(r'[^0-9.]', '', x.replace('.', '') if l in ('vi', 'id') else x.replace(',', '')))
    assert abs(f(P[l][2]) - f(P[l][3]) - f(SV[l][0])) < .01 and abs(12 * f(P[l][0]) - f(SV[l][1])) < .01, l
    P[l] = P[l][:5] + SV[l]
E_ = T['en']; en = dict(zip(K, E_)); en.update({k: v[0] for k, v in X.items()}); en['n4'] = 'mock tests'
def tile(big, lab, free, cls=''):   # free: a number / N5 or a text key
    fr = f'<span data-i="{free}">{en[free]}</span>' if free in K else free
    return f'<li class="{cls}"><b>{big}</b><span class="zl" data-i="{lab}">{en.get(lab, lab)}</span><em><i data-i="zf">{en["zf"]}</i>: {fr}</em></li>'
TILES = ''.join([tile('115','n4','6','w'), tile('15','r6','x6'), tile('0','r9','x9'), tile('∞','r8','7'), tile('∞','r7','1'), tile('N5<u>–</u>N1','zkq','N5','t')])
FREE = ''.join(f'<li><b>{n}</b><span data-i="{k}"></span></li>' for n, k in (('9,661','n1'),('2,136','n2'),('1,032','n3'))) + ''.join(f'<li class="c"><i class="ck"></i><span data-i="{k}">{en[k]}</span></li>' for k in ('r2','r3'))
SEC = f"""<!--premium--><section class="prem pad" id="premium">
  <div class="wrap">
    <div class="ztop">
      <div>
        <div class="eyebrow rv" data-i="ze">{en['ze']}</div>
        <h2 class="sec rv d1" data-i="zh">{en['zh']}</h2>
        <p class="lead rv d2" data-i="zl">{en['zl']}</p>
      </div>
      <div class="zcard rv d2" id="zcd" role="timer"><div class="zin">
        <div class="zbr jp"><span>Yuri Premium</span><span class="zw" aria-hidden="true">特別会員</span></div>
        <div class="zbig jp" id="zbig"></div>
        <div class="zft"><span id="zcl"></span><span class="zclock" id="zclock"></span></div>
      </div></div>
    </div>
    <div class="zfree rv"><h3 data-i="zfree">{X['zfree'][0]}</h3><ul>{FREE}</ul></div>
    <div class="zvel rv">
      <h3 class="jp">Premium</h3>
      <ul class="ztiles">{TILES}</ul>
      <div class="zoff">
        <div><span class="zotag" data-i="o1">{X['o1'][0]}</span><b class="zoy" data-i="o2">{X['o2'][0]}</b>
          <div class="zop"><s data-zp="2"></s><strong data-zp="3"></strong></div><span class="zosv" id="zosv"></span></div>
        <ul><li data-i="o3">{X['o3'][0]}</li><li id="zo5"></li><li id="zo6"></li></ul>
      </div>
      <div class="zpl">
        <div class="zone"><b data-i="p1m">{en['p1m']}</b><strong data-zp="0"></strong></div>
        <div class="zone"><b data-i="p3m">{en['p3m']}</b><strong data-zp="1"></strong></div>
      </div>
      <div class="zjft"><div><b data-i="pj">{en['pj']}</b><small data-i="pjs">{en['pjs']}</small></div><strong data-zp="4"></strong></div>
    </div>
    <p class="znote rv" data-i="znote">{en['znote']}</p>
  </div>
</section><!--/premium-->
"""
CSS = '''/*premium*/
.prem{padding-block:90px 80px;background:linear-gradient(var(--paper),var(--paper-2) 60%,var(--paper));--gold:#e6c883;--g1:linear-gradient(100deg,#f7e7b8,#d9b266 45%,#f3dfa6 70%,#c99c4c);--vel:radial-gradient(130% 120% at 12% 0,#2c6a4f 0,transparent 52%),radial-gradient(90% 90% at 100% 100%,#1c4a38 0,transparent 60%),#0f241c}
.ztop{display:grid;gap:34px;align-items:center}
.zcard{border-radius:22px;padding:1px;background:linear-gradient(130deg,#f3dfa6,rgba(201,156,76,.25) 35%,rgba(201,156,76,.15) 65%,#e2bf74);box-shadow:0 34px 60px -30px rgba(15,36,28,.65);width:100%;max-width:440px;justify-self:center}
.zin{position:relative;overflow:hidden;border-radius:21px;background:var(--vel);color:#f4eedd;aspect-ratio:1.62;padding:22px 24px;display:flex;flex-direction:column;justify-content:space-between}
.zin::after{content:"";position:absolute;inset:-40%;background:linear-gradient(105deg,transparent 44%,rgba(255,244,210,.16) 50%,transparent 56%);transform:translateX(-60%);animation:zsheen 7s ease-in-out infinite}
@keyframes zsheen{0%,55%{transform:translateX(-60%)}85%,100%{transform:translateX(60%)}}
.zbr{display:flex;justify-content:space-between;align-items:baseline;font-size:17px;font-weight:700;color:#f4eedd}.zw{font-size:12px;font-weight:400;letter-spacing:.28em;color:var(--gold);opacity:.85}
.ztop>*{min-width:0}
.zbig{display:flex;padding-bottom:.18em;margin-bottom:-.18em;align-items:baseline;gap:10px;font-weight:700;line-height:1.05;background:var(--g1);-webkit-background-clip:text;background-clip:text;color:transparent;font-size:clamp(34px,11vw,56px);letter-spacing:-.01em;white-space:nowrap}
.zbig.n{font-size:clamp(38px,11.4vw,54px);letter-spacing:.01em;font-variant-numeric:tabular-nums;font-feature-settings:'tnum'}.zbig small{font-family:Inter,Pretendard,"Noto Sans KR",system-ui,sans-serif;font-size:17px;font-weight:600;letter-spacing:0}
.zft{display:flex;justify-content:space-between;align-items:baseline;gap:12px;font-size:13.5px;color:#cfd9d0}.zclock{font-size:17px;font-weight:600;color:#f4eedd;font-variant-numeric:tabular-nums;letter-spacing:.06em;white-space:nowrap}
.prem h3{margin:0;font-size:20px;font-weight:650;line-height:1.3}
.zfree{margin-top:54px;padding:26px 22px;border-radius:24px;background:var(--card);border:1px solid var(--rule)}.zfree h3{color:var(--green-deep)}
.zfree ul,.ztiles{list-style:none;margin:18px 0 0;padding:0}
.zfree ul{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px 14px}.zfree li b{display:block;font-size:27px;font-weight:700;letter-spacing:-.02em;font-variant-numeric:tabular-nums}.zfree li span{font-size:14.5px;color:var(--ink-soft);overflow-wrap:anywhere}
.zfree li.c{display:flex;align-items:center;gap:12px}.zfree li.c span{color:var(--ink);font-size:16px;font-weight:600}
.ck{flex:none;width:14px;height:8px;border-left:2.5px solid var(--green);border-bottom:2.5px solid var(--green);transform:rotate(-45deg) translate(1px,-3px)}
.zvel{margin-top:16px;padding:30px 20px 22px;border-radius:28px;background:var(--vel);color:#f4eedd}.zvel h3{font-size:26px;font-weight:700;background:var(--g1);-webkit-background-clip:text;background-clip:text;color:transparent;width:max-content}
.ztiles{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:26px 16px}.ztiles li{min-width:0}
.ztiles b{display:block;font-size:46px;line-height:1.05;font-weight:700;letter-spacing:-.03em;color:var(--gold);font-variant-numeric:tabular-nums}.ztiles .w{grid-column:1/-1}.ztiles .w b{font-size:clamp(84px,25vw,132px);line-height:.95;letter-spacing:-.05em}.ztiles .t b{font-size:33px;line-height:1.46}.ztiles u{text-decoration:none;opacity:.6;margin:0 1px}
.zl{display:block;margin-top:6px;font-size:16px;font-weight:600;line-height:1.35;overflow-wrap:anywhere}.ztiles em{display:block;margin-top:3px;font-style:normal;font-size:13.5px;line-height:1.45;color:#a7b8ae}.ztiles em i{font-style:normal}
.zpl{display:grid;gap:10px;margin-top:12px}
.zone{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 14px;align-items:baseline;padding:16px 18px;border-radius:16px;background:rgba(255,255,255,.07)}
.zone b,.zjft b{font-size:16px;font-weight:600}.zone strong,.zjft strong{font-size:21px;font-weight:700;white-space:nowrap}
.zone em,.zone small{grid-column:1/-1;font-style:normal}.zone em{font-size:15px;font-weight:700}.zone small,.zjft small{font-size:13px;line-height:1.5}
.zoff{margin-top:36px;padding:26px 22px;border-radius:22px;background:linear-gradient(120deg,#fbf0cf,#e9cd8d 55%,#dcb667);color:#1f271f;display:grid;gap:22px}
.zotag{display:inline-block;padding:5px 12px;border-radius:999px;background:#143227;color:#f3dfa6;font-size:13.5px;font-weight:700;line-height:1.4}
.zoy{display:block;margin-top:14px;font-size:18px;font-weight:650}
.zop{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 14px;margin-top:2px}.zop s{font-size:19px;font-weight:600;color:#7a6a43;text-decoration-thickness:1.5px}.zop strong{font-size:clamp(42px,12.5vw,62px);line-height:1.1;font-weight:750;letter-spacing:-.035em;white-space:nowrap}
.zosv{display:inline-block;margin-top:6px;font-size:16px;font-weight:700;color:#1f5a43}
.zoff ul{list-style:none;margin:0;padding:18px 0 0;border-top:1px solid rgba(31,39,31,.18);display:grid;gap:11px;align-content:center}.zoff li{position:relative;padding-left:24px;font-size:15px;line-height:1.5}.zoff li:empty{display:none}
.zoff li::before{content:"";position:absolute;left:2px;top:.42em;width:12px;height:6px;border-left:2.2px solid #2c6a4f;border-bottom:2.2px solid #2c6a4f;transform:rotate(-45deg)}
.zy{background:linear-gradient(120deg,#f3e3b6,#dcb970);color:#20281f}.zy small{color:#4b4a33}
.zjft{display:flex;justify-content:space-between;align-items:center;gap:16px;margin-top:14px;padding:16px 18px 4px;border-top:1px solid rgba(244,238,221,.14)}.zjft small{display:block;margin-top:3px;color:#a7b8ae}
.nnote{margin:18px 0 0;font-size:14px;color:#b9c2bb}.nnote:empty{display:none}
.znote{margin:20px 0 0;font-size:13px;line-height:1.7;color:var(--ink-soft);max-width:80ch}
.zpill{display:inline-flex;align-items:center;gap:8px;margin-top:14px;font-size:14px;font-weight:650;color:var(--green-deep);text-decoration:none;border-bottom:1px solid currentColor;padding-bottom:2px;font-variant-numeric:tabular-nums}.zpill span{font-weight:500}
html[lang=my] .zbig,html[lang=ne] .zbig,html[lang=th] .zbig{line-height:1.45;font-size:clamp(30px,9vw,46px)}html[lang=my] .zbig.n,html[lang=ne] .zbig.n,html[lang=th] .zbig.n{line-height:1.05;font-size:clamp(38px,11.4vw,54px)}
@media (min-width:860px){.ztop{grid-template-columns:1.1fr 1fr;gap:64px}.zcard{max-width:460px;justify-self:end}.zfree{padding:32px 38px;margin-top:70px}.zfree ul{grid-template-columns:repeat(5,auto);justify-content:space-between;align-items:center}
.zvel{padding:44px 38px 30px}.ztiles{grid-template-columns:1.5fr 1fr 1fr 1fr;gap:38px 30px;align-items:start}.ztiles .w{grid-column:auto;grid-row:1/3;align-self:center}.ztiles .w b{font-size:clamp(120px,13vw,168px)}.ztiles .w .zl{font-size:21px}.ztiles .t{grid-column:span 2}.ztiles b{font-size:58px}.ztiles .t b{font-size:46px;line-height:1.33}.zoff{grid-template-columns:1fr 1.1fr;gap:44px;padding:34px 36px;margin-top:46px}.zoff ul{border-top:0;border-left:1px solid rgba(31,39,31,.18);padding:0 0 0 38px}.zpl{grid-template-columns:1fr 1fr;margin-top:12px}.zone{padding:20px 22px;align-content:center}}
@media (prefers-reduced-motion:reduce){.zin::after{display:none}}
/*/premium*/
'''
JS = '''/*premium-js*/
var ZP=%s,ZAT=%s,ZSOON="%s",zt0=0;
var ZMON=%s;
function zSoon(l,d){var a=ZSOON.split("-");d=d||new Date(+a[0],a[1]-1,1);if(l==="vi")return"tháng "+(d.getMonth()+1)+"/"+d.getFullYear();if(ZMON[l])return d.getFullYear()+" "+ZMON[l][d.getMonth()];return d.toLocaleDateString({zt:"zh-Hant-TW",tl:"fil",th:"th-TH-u-ca-gregory-nu-latn"}[l]||l,{year:"numeric",month:"long"})}
function zPaint(){var t=T[cur],left=ZAT-Date.now(),on=ZAT>0&&left>0,b=$("zbig");if(!b)return;
 var d=Math.floor(left/864e5),p=function(x){return String(x).padStart(2,"0")},ck=p(Math.floor(left%%864e5/36e5))+":"+p(Math.floor(left%%36e5/6e4))+":"+p(Math.floor(left%%6e4/1e3));
 b.className="zbig jp"+(on?" n":"");b.textContent=on?p(d)+":"+ck:ZAT>0?"Open":zSoon(cur);
 $("zcl").textContent=on?t.zu:ZAT>0?t.znow:t.zcs;$("zclock").textContent="";$("zcd").className=$("zcd").className.replace(/ ?tick/g,"")+(on?" tick":"");
 var z=$("zpill"),s=document.createElement("span");z.textContent="Premium";s.textContent=on?(d>0?"D-"+d:"D-DAY"):ZAT>0?t.znow:t.zsoon.replace("{0}",zSoon(cur));z.append(s);
 clearTimeout(zt0);if(on)zt0=setTimeout(zPaint,1000-Date.now()%%1000)}
function zSet(){document.querySelectorAll("[data-zp]").forEach(function(e){e.textContent=ZP[cur][+e.getAttribute("data-zp")]});var t=T[cur],q=ZP[cur];$("zosv").textContent=t.o4.replace("{0}",q[5]);$("zo5").textContent=t.o5.replace("{0}",q[6]);$("zo6").textContent=t.o6.split("{0}").join(q[2]);zPaint()}
/*/premium-js*/
''' 
import datetime
ms = int(datetime.datetime.fromisoformat(AT).timestamp() * 1000) if AT else 0
js = JS % (json.dumps(P, ensure_ascii=False), ms, SOON, json.dumps(MON, ensure_ascii=False))

# --- mock test counts (v112): JLPT 25 -> 90 (N5 10, N4-N1 20 each), JFT-Basic 18 -> 25
LIVE = '--live' in sys.argv
OLD = {  # key: (old text piece, new text piece); the old piece is found once per language, a second run finds the new one
'en':{'f4p':('Take 25 JLPT mock tests with listening, 5 for each level from N5 to N1, in the real test format.','Take 90 JLPT mock tests with listening (10 for N5, 20 each for N4 to N1) in the real test format.'),'f5p':('18 JFT-Basic mock tests','25 JFT-Basic mock tests'),'a7':('There are 18 JFT-Basic','There are 25 JFT-Basic'),'b2s':('25 JLPT and 18 JFT-Basic','90 JLPT and 25 JFT-Basic')},
'ko':{'f4p':('N5부터 N1까지 청해가 들어간 JLPT 모의고사 25회(레벨별 5회)를','청해가 들어간 JLPT 모의고사 90회(N5 10회, N4~N1 각 20회)를'),'f5p':('모의고사 18회.','모의고사 25회.'),'a7':('모의고사 18회가','모의고사 25회가'),'b2s':('JLPT 25회·JFT-Basic 18회','JLPT 90회·JFT-Basic 25회')},
'vi':{'f4p':('Làm 25 đề thi thử JLPT có phần nghe hiểu, mỗi cấp độ từ N5 đến N1 có 5 đề, đúng định dạng đề thật.','Làm 90 đề thi thử JLPT có phần nghe hiểu (N5 10 đề, N4–N1 mỗi cấp độ 20 đề), đúng định dạng đề thật.'),'f5p':('18 đề thi thử JFT-Basic','25 đề thi thử JFT-Basic'),'a7':('18 đề thi thử JFT-Basic','25 đề thi thử JFT-Basic'),'b2s':('25 đề JLPT và 18 đề','90 đề JLPT và 25 đề')},
'id':{'f4p':('Kerjakan 25 simulasi JLPT dengan bagian mendengarkan, 5 untuk setiap level dari N5 sampai N1, dengan format ujian asli.','Kerjakan 90 simulasi JLPT dengan bagian mendengarkan (N5 10, N4–N1 masing-masing 20) dengan format ujian asli.'),'f5p':('18 simulasi JFT-Basic','25 simulasi JFT-Basic'),'a7':('18 simulasi JFT-Basic','25 simulasi JFT-Basic'),'b2s':('25 tes JLPT dan 18 tes','90 tes JLPT dan 25 tes')},
'th':{'f4p':('ทำข้อสอบจำลอง JLPT ที่มีพาร์ตการฟัง 25 ชุด ระดับละ 5 ชุดตั้งแต่ N5 ถึง N1 ในรูปแบบเหมือนสอบจริง','ทำข้อสอบจำลอง JLPT ที่มีพาร์ตการฟัง 90 ชุด (N5 10 ชุด, N4–N1 ระดับละ 20 ชุด) ในรูปแบบเหมือนสอบจริง'),'f5p':('JFT-Basic 18 ชุด','JFT-Basic 25 ชุด'),'a7':('JFT-Basic 18 ชุด','JFT-Basic 25 ชุด'),'b2s':('JLPT 25 ชุดและ JFT-Basic 18 ชุด','JLPT 90 ชุดและ JFT-Basic 25 ชุด')},
'tl':{'f4p':('Sumagot ng 25 JLPT mock test na may listening, 5 sa bawat level mula N5 hanggang N1, na kagaya ng totoong exam.','Sumagot ng 90 JLPT mock test na may listening (10 sa N5, tig-20 sa N4 hanggang N1), na kagaya ng totoong exam.'),'f5p':('18 JFT-Basic mock test','25 JFT-Basic mock test'),'a7':('May 18 JFT-Basic','May 25 JFT-Basic'),'b2s':('25 JLPT at 18 JFT-Basic','90 JLPT at 25 JFT-Basic')},
'zt':{'f4p':('從 N5 到 N1 含聽解的 JLPT 模擬考 25 回（每級 5 回）','含聽解的 JLPT 模擬考 90 回（N5 10 回，N4～N1 各 20 回）'),'f5p':('模擬考 18 回','模擬考 25 回'),'a7':('有 18 回','有 25 回'),'b2s':('JLPT 25 回、JFT-Basic 18 回','JLPT 90 回、JFT-Basic 25 回')},
'my':{'f4p':('N5 မှ N1 အထိ အဆင့်တိုင်း 5 စုံစီ၊ နားထောင်ခြင်း ပါဝင်တဲ့ JLPT စမ်းသပ်စာမေးပွဲ 25 စုံကို','နားထောင်ခြင်း ပါဝင်တဲ့ JLPT စမ်းသပ်စာမေးပွဲ 90 စုံ (N5 10 စုံ၊ N4–N1 အဆင့်တိုင်း 20 စုံစီ) ကို'),'f5p':('စမ်းသပ်စာမေးပွဲ 18 စုံ','စမ်းသပ်စာမေးပွဲ 25 စုံ'),'a7':('စမ်းသပ်စာမေးပွဲ 18 စုံ','စမ်းသပ်စာမေးပွဲ 25 စုံ'),'b2s':('JLPT 25 ကြိမ်နဲ့ JFT-Basic 18 ကြိမ်','JLPT 90 စုံနဲ့ JFT-Basic 25 စုံ')},
'ne':{'f4p':('N5 देखि N1 सम्म हरेक लेभलमा 5 वटा गरी सुनाइसहितका 25 वटा JLPT नमुना परीक्षा','सुनाइसहितका 90 वटा JLPT नमुना परीक्षा (N5 मा 10, N4–N1 हरेक तहमा 20)'),'f5p':('18 वटा JFT-Basic','25 वटा JFT-Basic'),'a7':('18 वटा JFT-Basic','25 वटा JFT-Basic'),'b2s':('JLPT 25 र JFT-Basic 18 परीक्षा','JLPT 90 र JFT-Basic 25 परीक्षा')},
}
NOTE = {'en':' You have {0} now and all {1} from the next update.','ko':' 지금은 {0}회, 다음 업데이트부터 {1}회예요.','vi':' Hiện có {0} đề, từ bản cập nhật tới sẽ có đủ {1} đề.','id':' Sekarang ada {0}, dan mulai pembaruan berikutnya menjadi {1}.','th':' ตอนนี้มี {0} ชุด และจะครบ {1} ชุดตั้งแต่อัปเดตครั้งถัดไป','tl':' {0} ang nasa app ngayon, at magiging {1} simula sa susunod na update.','zt':'目前有 {0} 回，下次更新起增加到 {1} 回。','my':' အခု {0} စုံ ရှိပြီး နောက်အပ်ဒိတ်ကစပြီး {1} စုံ ဖြစ်ပါမယ်။','ne':' अहिले {0} वटा छन्, अर्को अपडेटदेखि {1} वटा हुन्छन्।'}
REC = {'en':' Listening uses recorded audio.','ko':' 청해는 녹음 음성으로 나와요.','vi':' Phần nghe dùng giọng đọc thu âm.','id':' Bagian menyimak memakai audio rekaman.','th':' พาร์ตการฟังใช้เสียงที่บันทึกไว้','tl':' Recorded na audio ang ginagamit sa pakikinig.','zt':'聽解使用錄音語音。','my':' နားထောင်ခြင်းမှာ အသံသွင်းထားတဲ့ အသံကို သုံးပါတယ်။','ne':' सुनाइमा रेकर्ड गरिएको आवाज प्रयोग हुन्छ।'}
F5C = {'en':'Listening included','ko':'청해 포함','vi':'Có phần nghe','id':'Ada bagian menyimak','th':'มีพาร์ตการฟัง','tl':'May pakikinig','zt':'含聽解','my':'နားထောင်ခြင်း ပါဝင်','ne':'सुनाइसहित'}
def counts(D):
    for l in D:
        t = D[l]
        for k, (a, b) in OLD[l].items():
            if b not in t[k]: assert t[k].count(a) == 1, (l, k); t[k] = t[k].replace(a, b)
        for k, x, y in (('f4p', 25, 90), ('f5p', 18, 25), ('nn', 43, 115)):
            n = NOTE[l].format(x, y); t[k] = '' if k == 'nn' else t[k].replace(REC[l], '').replace(n, '')
            if not LIVE: t[k] = (t[k] + n).strip()
        t['f5c'] = F5C[l]
    D['my']['f1p'] = D['my']['f1p'].replace('ကွန်ဗီးနီးယန့်စတိုး', 'ကွန်ဗီနီစတိုးဆိုင်')
def strip(s, a, b): return re.sub(re.escape(a) + r'.*?' + re.escape(b) + r'\n?', '', s, flags=re.S)
for f in ['home.html'] + sorted(glob.glob('??/index.html')):
    s = open(f, encoding='utf-8').read()
    if 'var T={"en"' not in s: continue
    s = strip(s, '<!--premium-->', '<!--/premium-->'); s = strip(s, '/*premium*/', '/*/premium*/'); s = strip(s, '/*premium-js*/', '/*/premium-js*/')
    s = strip(s, '<!--zpill-->', '<!--/zpill-->'); s = strip(s, '<!--zq-->', '<!--/zq-->'); s = strip(s, '<!--zn-->', '<!--/zn-->'); s = s.replace('zSet();/*z*/', '')
    def one(a, b, n=1):
        global s; assert s.count(a) >= 1, (f, a[:50]); s = s.replace(a, b, n)
    s = re.sub(r'data-n="(43|115)"', 'data-n="115"', s); s = strip(s, '<!--nn-->', '<!--/nn-->')
    i = s.index('id="ngrid"'); j = s.index('</div>\n  </div>\n</section>', i) if '</div>\n  </div>\n</section>' in s[i:] else -1; assert j > 0, f
    s = s[:j + 7] + '<!--nn--><p class="nnote" data-i="nn"></p><!--/nn-->\n' + s[j + 7:]
    one('</style>', CSS + '</style>')
    one('<section class="watch', SEC + '<section class="watch')
    s = s.replace('<a href="#biz" data-i="nb">Business</a>', '<!--zn--><a href="#premium" data-i="np">Premium</a><!--/zn--><a href="#biz" data-i="nb">Business</a>')
    i = s.index('data-i="m">'); j = s.index('</div>', i) + 6; s = s[:j] + '<!--zpill--><a class="zpill rise" style="animation-delay:3.05s" id="zpill" href="#premium"></a><!--/zpill-->' + s[j:]
    one('<details><summary data-i="q4">', f'<!--zq--><details><summary data-i="q8">{en["q8"]}</summary><p data-i="a8">{en["a8"]}</p></details><!--/zq--><details><summary data-i="q4">')
    a = s.index('var T={"en"'); b = s.index('};\nvar Q=', a) + 1; D = json.loads(s[a + 6:b])
    for l in D: D[l].update(dict(zip(K, T[l]))); D[l].update({k: v[list(T).index(l)] for k, v in X.items() if k != 'zday'})
    counts(D)
    s = s[:a + 6] + json.dumps(D, ensure_ascii=False) + s[b:]
    one('var cur,qi=', js + 'var cur,qi='); one(' if(!answered)renderQ();else{', ' zSet();/*z*/if(!answered)renderQ();else{')
    open(f, 'w', encoding='utf-8').write(s); print('ok', f)
