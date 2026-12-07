"""Christmas Fan Quiz (แฟนพันธุ์แท้คริสต์มาส): 30 mixed questions, 6 per language, hidden behind billboards.
Writes content/fanpan.json, content/fanpan-review.csv and web/games/fanpan/data.js.
Picture questions (jigsaw, fast) only ask "what/where is this?" so the photo is needed to answer.
Every fact web-checked; every photo from Wikimedia Commons with author + licence. Run: python3 tools/fanpan_content.py"""
import csv, json, pathlib
from collections import Counter
root = pathlib.Path(__file__).resolve().parent.parent

def img(file, author, lic):
    u = file.replace(' ', '_')
    return {'file': file, 'author': author, 'license': lic,
            'url': f'https://commons.wikimedia.org/wiki/Special:FilePath/{u}?width=1600',
            'page': f'https://commons.wikimedia.org/wiki/File:{u}'}

WHAT = ('What is this?', 'นี่คืออะไร')
SEEN = ('What did you see?', 'เมื่อกี้เห็นอะไร')

def pic(id, round, lang, country, ask, a_en, a_th, note_en, note_th, source, image, check=''):
    return dict(id=id, round=round, lang=lang, country=country, q_en=ask[0], q_th=ask[1], a_en=a_en, a_th=a_th,
                note_en=note_en, note_th=note_th, source=source, image=image, check=check)

def text(id, lang, country, q_en, q_th, a_en, a_th, note_en, note_th, source, check=''):
    return dict(id=id, round='billboard', lang=lang, country=country, q_en=q_en, q_th=q_th, a_en=a_en, a_th=a_th,
                note_en=note_en, note_th=note_th, source=source, check=check)

def clues(id, lang, country, en, th, a_en, a_th, note_en, note_th, source, check=''):
    return dict(id=id, round='clues', lang=lang, country=country, clues_en=en, clues_th=th, a_en=a_en, a_th=a_th,
                note_en=note_en, note_th=note_th, source=source, check=check)

Q = [
 # ===================== English (UK · Australia · Scotland) =====================
 pic('en-crackers', 'jigsaw', 'en', 'UK', ('What are these?', 'สิ่งเหล่านี้คืออะไร'), 'Christmas crackers', 'แครกเกอร์คริสต์มาส',
     'Two people pull a cracker until it goes BANG. Inside there is a paper hat, a joke and a small toy. Tom Smith of London is usually named as the inventor (1847), but other sweet-makers also claimed the idea.',
     'คนสองคนดึงแครกเกอร์จนดังปัง ข้างในมีหมวกกระดาษ มุกตลก และของเล่นชิ้นเล็ก มักยกให้ทอม สมิธ ชาวลอนดอนเป็นผู้คิดค้นเมื่อปี 1847 แต่ก็มีคนทำขนมรายอื่นอ้างว่าคิดได้ก่อนเช่นกัน',
     'https://www.vam.ac.uk/articles/the-christmas-cracker | https://www.whodoyouthinkyouaremagazine.com/feature/who-invented-christmas-crackers',
     img('Christmas cracker table.jpg', 'Amelia Wells', 'CC BY 2.0'), 'ประวัติผู้คิดค้นยังถกเถียงกันอยู่'),
 pic('en-trafalgar', 'jigsaw', 'en', 'UK', ('Which city is this?', 'ที่นี่คือเมืองอะไร'), 'London (Trafalgar Square)', 'ลอนดอน (จัตุรัสทราฟัลการ์)',
     'Since 1947 the city of Oslo in Norway has sent this tree to London every year, to say thank you for Britain’s help in World War II.',
     'ตั้งแต่ปี 1947 เมืองออสโลของนอร์เวย์ส่งต้นไม้นี้มาให้ลอนดอนทุกปี เพื่อขอบคุณที่อังกฤษช่วยเหลือในสงครามโลกครั้งที่ 2',
     'https://www.london.gov.uk/who-we-are/city-halls-buildings-and-squares/trafalgar-square/christmas',
     img('Norwegian Christmas tree in Trafalgar Square - geograph.org.uk - 4777824.jpg', 'Roger Davies', 'CC BY-SA 2.0'),
     'ข้อนี้ยาก ถ้านักเรียนตอบ "อังกฤษ" ครูอาจให้คะแนนบางส่วน'),
 pic('en-pudding', 'fast', 'en', 'UK', SEEN, 'A Christmas pudding (on fire!)', 'พุดดิ้งคริสต์มาส (ที่ถูกจุดไฟ)',
     'Many British families set the pudding on fire for a few seconds before serving it.', 'หลายครอบครัวในอังกฤษจุดไฟบนพุดดิ้งไม่กี่วินาทีก่อนเสิร์ฟ',
     'https://commons.wikimedia.org/wiki/File:Christmas_Pudding_Being_Flamed.JPG', img('Christmas Pudding Being Flamed.JPG', 'Jamesscottbrown', 'CC BY 3.0'),
     'แหล่งยืนยันเรื่องจุดไฟคือคำอธิบายภาพใน Commons เท่านั้น'),
 text('en-summer', 'en', 'Australia', 'In Australia, what season is it at Christmas?', 'ที่ออสเตรเลีย ช่วงคริสต์มาสเป็นฤดูอะไร', 'Summer', 'ฤดูร้อน',
      'Australia is in the southern hemisphere, so many families have Christmas lunch outside, at the beach or with a barbecue.',
      'ออสเตรเลียอยู่ซีกโลกใต้ หลายครอบครัวจึงกินมื้อกลางวันวันคริสต์มาสกลางแจ้ง ที่ชายหาด หรือปิ้งบาร์บีคิว',
      'https://www.sbs.com.au/language/english/en/podcast-episode/whats-christmas-like-in-australia/g427bt6vh'),
 text('en-boxing', 'en', 'UK', 'In Britain, what is the name of the holiday on 26 December?', 'ในอังกฤษ วันหยุดวันที่ 26 ธันวาคมเรียกว่าอะไร',
      'Boxing Day', 'บ็อกซิงเดย์ (Boxing Day)',
      'It has nothing to do with the sport of boxing. The name probably comes from “Christmas boxes” of money and gifts given to servants and workers – but historians still disagree.',
      'ชื่อนี้ไม่เกี่ยวกับกีฬาชกมวย น่าจะมาจาก "กล่องคริสต์มาส" ที่ใส่เงินและของขวัญให้คนรับใช้และคนงาน แต่นักประวัติศาสตร์ยังเห็นไม่ตรงกัน',
      'https://britannica.com/topic/Boxing-Day | https://www.nationalgeographic.com/history/article/boxing-day-history-traditions', 'ที่มาของชื่อมีหลายทฤษฎี'),
 clues('en-hogmanay', 'en', 'Scotland (UK)',
       ['It is a celebration in Scotland.', 'It happens on 31 December.', 'People sing “Auld Lang Syne” at midnight.',
        'The first visitor after midnight brings luck (“first-footing”).', 'Edinburgh has a giant street party for it.'],
       ['เป็นงานฉลองในสกอตแลนด์', 'จัดในวันที่ 31 ธันวาคม', 'ตอนเที่ยงคืนคนจะร้องเพลง Auld Lang Syne',
        'แขกคนแรกที่เข้าบ้านหลังเที่ยงคืนนำโชคมาให้', 'เมืองเอดินบะระจัดปาร์ตี้ริมถนนขนาดใหญ่'],
       'Hogmanay (Scottish New Year)', 'ฮอกมาเน (ปีใหม่สกอตแลนด์)',
       'The words of “Auld Lang Syne” were written by the Scottish poet Robert Burns. The title means “for old times’ sake”.',
       'เนื้อเพลง Auld Lang Syne เขียนโดยกวีชาวสกอต โรเบิร์ต เบิร์นส์ ชื่อเพลงแปลว่า "เพื่อวันวานที่ผ่านมา"',
       'https://edinburgh.org/blog/have-a-traditional-new-year-in-edinburgh | https://www.visitscotland.com/blog/culture/auld-lang-syne'),
 # ===================== French (France) =====================
 pic('fr-buche', 'jigsaw', 'fr', 'France', WHAT, 'A bûche de Noël (Christmas log cake)', 'บูชเดอโนเอล (เค้กขอนไม้คริสต์มาส)',
     'It looks like the wooden log that families once burned in the fireplace at Christmas. In a Statista survey, 62% of French people said they would eat one on Christmas Eve.',
     'หน้าตาเลียนแบบขอนไม้ที่ครอบครัวสมัยก่อนเผาในเตาผิงช่วงคริสต์มาส ผลสำรวจของ Statista พบว่าคนฝรั่งเศสร้อยละ 62 ตั้งใจจะกินในคืนคริสต์มาสอีฟ',
     'https://fr.statista.com/infographie/amp/33669/mets-et-plats-les-plus-populaires-au-reveillon-de-noel-par-pays | https://www.aol.com/12-french-christmas-traditions-oh-020000725.html',
     img('Bûche de Noël chocolat framboise maison.jpg', 'Jebulon', 'CC0')),
 pic('fr-galette', 'fast', 'fr', 'France', SEEN, 'A galette des rois (kings’ cake) with a paper crown', 'กาแล็ตเดรัว (เค้กของกษัตริย์) กับมงกุฎกระดาษ',
     'French people eat it in January for Epiphany. A tiny figure (la fève) is hidden inside; whoever finds it wears the crown. At the President’s palace, the galette has no fève – a republic does not crown a king.',
     'คนฝรั่งเศสกินในเดือนมกราคมช่วงวันสมโภชพระคริสต์แสดงองค์ ข้างในซ่อนตุ๊กตาจิ๋ว (แฟฟ) ใครเจอได้สวมมงกุฎ แต่ที่ทำเนียบประธานาธิบดีจะไม่มีแฟฟ เพราะสาธารณรัฐไม่สวมมงกุฎให้ใครเป็นกษัตริย์',
     'https://www.futura-sciences.com/sciences/actualites/evenements-elysee-galette-cache-detail-na-rien-anodin-129868/ | https://www.europe1.fr/societe/pourquoi-mange-t-on-de-la-galette-des-rois-pour-lepiphanie-4159005',
     img('Galette des rois exemple.jpg', 'Steph Gray', 'CC BY-SA 2.0')),
 pic('fr-santons', 'fast', 'fr', 'France (Provence)', ('What are these small clay figures called?', 'ตุ๊กตาดินเผาตัวเล็กพวกนี้เรียกว่าอะไร'),
     'Santons (“little saints”) from Provence', 'ซองตง ("นักบุญตัวน้อย") จากแคว้นโพรวองซ์',
     'Santons show a Christmas scene and also everyday village people, like the baker and the shepherd.', 'ซองตงใช้จัดฉากพระกุมารประสูติ และยังมีตัวละครชาวบ้าน เช่น คนอบขนมปังและคนเลี้ยงแกะ',
     'https://provence-alpes-cotedazur.com/en/things-to-do/culture-and-heritage/traditions/provencal-creche/ | https://www.futura-sciences.com/planete/questions-reponses/culture-santons-provence-sont-leurs-origines-trouve-t-on-plus-beaux-5308/',
     img('Crèche de noël provençale en santons carbonel.JPG', 'Paul Munhoven', 'CC BY-SA 3.0'), 'ต้นกำเนิดมีหลายสมมติฐาน'),
 text('fr-reveillon', 'fr', 'France', 'What is the name of the big family dinner in France on the night of 24 December?', 'มื้อค่ำใหญ่ของครอบครัวฝรั่งเศสในคืนวันที่ 24 ธันวาคม เรียกว่าอะไร',
      'Le Réveillon (de Noël)', 'เรอเวยง (réveillon)',
      'The name comes from the verb réveiller, “to wake up”, because people stay up late for this meal.', 'ชื่อมาจากกริยา réveiller แปลว่า "ตื่น" เพราะคนจะอยู่ดึกเพื่อกินมื้อนี้',
      'https://go.france24.com/en/europe/20231225-how-french-celebrate-christmas-traditions-holiday-markets-buche-noel-oysters-champagne'),
 text('fr-shoes', 'fr', 'France', 'In France, what do children put by the fireplace for Père Noël: socks or shoes?', 'ในฝรั่งเศส เด็ก ๆ วางอะไรไว้ข้างเตาผิงให้ปาปาโนเอล ถุงเท้าหรือรองเท้า',
      'Shoes', 'รองเท้า',
      'Père Noël leaves small gifts in children’s shoes, not stockings. Since 1962, every child who writes to Père Noël gets a postcard back from the French post office.',
      'ปาปาโนเอลใส่ของขวัญชิ้นเล็กไว้ในรองเท้า ไม่ใช่ถุงเท้า และตั้งแต่ปี 1962 เด็กทุกคนที่เขียนจดหมายถึงปาปาโนเอลจะได้รับโปสการ์ดตอบกลับจากไปรษณีย์ฝรั่งเศส',
      'https://www.connexionfrance.com/article/Archive/Shoes-off-for-Le-Pere-Noel | https://www.leshuttle.com/uk-en/discover/traveller-guides/french-christmas-traditions',
      'ปัจจุบันบางบ้านวางของขวัญใต้ต้นคริสต์มาสแทน'),
 clues('fr-strasbourg', 'fr', 'France',
       ['It is in France.', 'It started in 1570.', 'It is in the Alsace region, near Germany.',
        'Its old name is “Christkindelsmärik”.', 'It is a famous Christmas market.'],
       ['อยู่ในฝรั่งเศส', 'เริ่มขึ้นในปี 1570', 'อยู่ในแคว้นอาลซัส ใกล้ชายแดนเยอรมนี', 'ชื่อเก่าคือ "Christkindelsmärik"', 'เป็นตลาดคริสต์มาสชื่อดัง'],
       'The Strasbourg Christmas market', 'ตลาดคริสต์มาสเมืองสตราสบูร์ก',
       'Christkindelsmärik means “market of the Christ Child”. For a long time it was the only Christmas market in France.',
       'Christkindelsmärik แปลว่า "ตลาดของพระกุมาร" และเป็นตลาดคริสต์มาสแห่งเดียวในฝรั่งเศสอยู่นานหลายร้อยปี',
       'https://www.strasbourg.eu/en/web/noel/w/place-christkindelsmarik'),
 # ===================== Russian (Russia) =====================
 pic('ru-olivier', 'jigsaw', 'ru', 'Russia', WHAT, 'Olivier salad (salat Olivye)', 'สลัดโอลิวิเย',
     'It is on almost every Russian New Year table. Many countries call it “Russian salad”, but it is named after a chef, Lucien Olivier.',
     'แทบทุกบ้านในรัสเซียต้องมีในวันปีใหม่ หลายประเทศเรียกว่า "สลัดรัสเซีย" แต่ชื่อจริงมาจากพ่อครัวชื่อลูเซียง โอลิวิเย',
     'https://hse.ru/recommends/news/327505843.html | https://en.wikipedia.org/wiki/Olivier_salad', img('Салат Оливье 03.jpg', 'Pannet', 'CC BY-SA 4.0')),
 pic('ru-dedmoroz', 'fast', 'ru', 'Russia', ('Who are these two?', 'สองคนนี้คือใคร'), 'Ded Moroz (Grandfather Frost) and Snegurochka (the Snow Maiden)',
     'เดด โมรอซ (ปู่น้ำแข็ง) กับสเนกูโรชกา (สาวหิมะ)',
     'They bring presents at New Year, not at Christmas. Snegurochka became his granddaughter and helper in the Soviet period.',
     'ทั้งคู่นำของขวัญมาให้ในวันปีใหม่ ไม่ใช่วันคริสต์มาส และสเนกูโรชกากลายเป็นหลานสาวและผู้ช่วยของเดด โมรอซในสมัยโซเวียต',
     'https://en.wikipedia.org/wiki/Snegurochka | https://www.rbth.com/travel/326245-santa-claus-granddaughter-snow-maiden/amp',
     img('Ded Moroz in Voronezh.jpg', 'Шалин (Shalin)', 'CC BY-SA 3.0'), 'ผมดูภาพเองไม่ได้ อาศัยคำอธิบายใน Commons ขอครูดูภาพยืนยัน'),
 text('ru-jan7', 'ru', 'Russia', 'On what date do most Russians celebrate Christmas?', 'คนรัสเซียส่วนใหญ่ฉลองคริสต์มาสวันที่เท่าไร', '7 January', '7 มกราคม',
      'The Russian Orthodox Church still uses the old Julian calendar, which is 13 days behind. In Russia, New Year is the bigger holiday.',
      'คริสตจักรออร์ทอดอกซ์รัสเซียยังใช้ปฏิทินจูเลียนซึ่งช้ากว่า 13 วัน และในรัสเซียปีใหม่เป็นเทศกาลที่ใหญ่กว่าคริสต์มาส',
      'https://www.themoscowtimes.com/2014/01/13/old-new-year-has-enduring-popularity-in-russia'),
 text('ru-yolka', 'ru', 'Russia', 'In Russia, the decorated tree is not called a “Christmas tree”. What is it called?', 'ในรัสเซีย ต้นไม้ประดับไม่ได้เรียกว่า "ต้นคริสต์มาส" แล้วเรียกว่าอะไร',
      'A New Year tree (yolka, ёлка)', 'ต้นปีใหม่ (ยอลกา ёлка)',
      'Christmas was banned in the Soviet Union, so in 1935 the tree came back as a New Year tree. Yolka means “spruce tree”.',
      'สมัยโซเวียตห้ามฉลองคริสต์มาส ในปี 1935 ต้นไม้จึงกลับมาในฐานะต้นปีใหม่ คำว่ายอลกาแปลว่า "ต้นสน"',
      'https://www.npr.org/2015/12/19/460186573/dont-call-it-a-christmas-tree-how-russias-yolka-survived-the-revolution | https://en.wikipedia.org/wiki/Novy_God'),
 clues('ru-oldny', 'ru', 'Russia',
       ['It is a holiday in Russia.', 'It is in January.', 'It comes from the old Julian calendar.', 'It is on the night of 13–14 January.', 'Its name sounds strange: “old” and “new” together.'],
       ['เป็นเทศกาลในรัสเซีย', 'อยู่ในเดือนมกราคม', 'มาจากปฏิทินจูเลียนแบบเก่า', 'ตรงกับคืนวันที่ 13 ต่อ 14 มกราคม', 'ชื่อฟังแปลก มีทั้งคำว่า "เก่า" และ "ใหม่"'],
       'Old New Year (Staryi Novyi God)', 'ปีใหม่เก่า (สตารืย โนวืย ก็อด)',
       'It is not an official holiday, but in a 2014 poll about half of Russians said they would celebrate it.', 'ไม่ใช่วันหยุดราชการ แต่ผลสำรวจปี 2014 พบว่าคนรัสเซียราวครึ่งหนึ่งตั้งใจจะฉลอง',
       'https://www.themoscowtimes.com/2014/01/13/old-new-year-has-enduring-popularity-in-russia'),
 clues('ru-ustyug', 'ru', 'Russia',
       ['It is a small town in northern Russia.', 'It is about 870 years old.', 'Every year it gets many letters from children.',
        'There is a big wooden house there.', 'It is the official home of Ded Moroz.'],
       ['เป็นเมืองเล็ก ๆ ทางเหนือของรัสเซีย', 'มีอายุราว 870 ปี', 'ทุกปีมีจดหมายจากเด็ก ๆ ส่งมามากมาย', 'ที่นั่นมีบ้านไม้หลังใหญ่', 'เป็นบ้านอย่างเป็นทางการของเดด โมรอซ'],
       'Veliky Ustyug', 'เวลิกีอุสตยุก',
       'The town was named Ded Moroz’s home in 1998 as a tourism project. Between 2003 and 2010 it received about 2 million letters.',
       'เมืองนี้ได้รับการประกาศเป็นบ้านของเดด โมรอซในปี 1998 เพื่อส่งเสริมการท่องเที่ยว ระหว่างปี 2003–2010 มีจดหมายส่งมาราว 2 ล้านฉบับ',
       'https://en.wikipedia.org/wiki/Ded_Moroz | https://en.wikipedia.org/wiki/Veliky_Ustyug',
       'อายุเมือง (ก่อตั้งปี 1147) มาจาก Wikipedia และบ้านเดด โมรอซเป็นโครงการท่องเที่ยว ไม่ใช่ตำนานเก่าแก่'),
 # ===================== Korean (South Korea) =====================
 pic('ko-tteokguk', 'jigsaw', 'ko', 'South Korea', WHAT, 'Tteokguk (rice-cake soup) – this bowl also has dumplings', 'ต็อกกุก (ซุปต็อก) – ชามนี้ใส่เกี๊ยวด้วย',
     'Koreans eat it at Seollal (Korean New Year) to “become one year older”. People used to ask “How many bowls of tteokguk have you eaten?” to mean “How old are you?”',
     'คนเกาหลีกินในวันซอลลัล (ปีใหม่เกาหลี) เพื่อ "อายุเพิ่มขึ้นหนึ่งปี" สมัยก่อนคนถามว่า "กินต็อกกุกมาแล้วกี่ชาม" แทนการถามอายุ',
     'https://www.korea.net/NewsFocus/Culture/view?articleId=227765 | https://en.wikipedia.org/wiki/Tteokguk',
     img('Korean.food-Tteok.mandu.guk-01.jpg', 'stuart_spivack (Flickr)', 'CC BY-SA 2.0'), 'ภาพเป็นต็อกมันดูกุก (ต็อกกุกใส่เกี๊ยว) จึงรับคำตอบ "ต็อกกุก" ได้'),
 pic('ko-bosingak', 'jigsaw', 'ko', 'South Korea', ('What is this building in Seoul, and what happens here on 31 December?', 'อาคารนี้ในกรุงโซลคืออะไร และวันที่ 31 ธันวาคมมีอะไรเกิดขึ้นที่นี่'),
     'Bosingak bell pavilion – the bell is rung 33 times at midnight', 'หอระฆังโพชินกัก – ตีระฆัง 33 ครั้งตอนเที่ยงคืน',
     'The number 33 comes from Buddhism and stands for peace and safety. More than 100,000 people come to watch.',
     'เลข 33 มาจากพุทธศาสนา หมายถึงความสงบและปลอดภัย มีคนมาร่วมงานมากกว่า 100,000 คน',
     'https://www.koreatimes.co.kr/amp/lifestyle/travel-food/20251230/your-guide-to-new-years-eve-celebrations-in-seoul | https://www.koreatimes.co.kr/southkorea/society/20210112/bosingak-bell-ringing-ceremony-becomes-seouls-future-heritage-for-january',
     img('Bosingak, Seoul.jpg', 'Tristan Surtel', 'CC BY-SA 4.0'), 'ข้อยาก ถ้าตอบได้แค่ "ตีระฆัง" ครูอาจให้คะแนนบางส่วน'),
 pic('ko-yut', 'fast', 'ko', 'South Korea', ('What game is this?', 'นี่คือเกมอะไร'), 'Yunnori (yut nori)', 'ยุดโนรี (윷놀이)',
     'Families play it at Seollal. You throw four wooden sticks; the results are called do, gae, geol, yut and mo – often explained as pig, dog, sheep, cow and horse.',
     'ครอบครัวเล่นกันในวันซอลลัล โยนไม้ 4 อัน ผลที่ออกเรียกว่า โด แก กอล ยุด โม ซึ่งมักอธิบายว่าหมายถึง หมู หมา แกะ วัว ม้า',
     'https://www.korea.net/NewsFocus/HonoraryReporters/view?articleId=194779', img('Yut Nori.jpg', 'Dominiquedo17', 'CC BY-SA 4.0'),
     'ความหมายเป็นชื่อสัตว์เป็นการตีความ นักวิชาการบางคนยังตั้งข้อสงสัย'),
 text('ko-holiday', 'ko', 'South Korea', 'Is Christmas a public holiday in South Korea? Yes or no?', 'คริสต์มาสเป็นวันหยุดราชการในเกาหลีใต้หรือไม่', 'Yes', 'ใช่',
      'South Korea made 25 December a public holiday in 1949. It is the only country in East Asia that does this; in Japan it is a normal working day.',
      'เกาหลีใต้ประกาศให้ 25 ธันวาคมเป็นวันหยุดราชการในปี 1949 และเป็นประเทศเดียวในเอเชียตะวันออกที่ทำเช่นนี้ ส่วนญี่ปุ่นยังเป็นวันทำงานปกติ',
      'https://view.asiae.co.kr/en/article/2022122311292534826 | https://food52.com/blog/24848-christmas-in-korea-history',
      'บางแหล่งระบุว่าเริ่มหยุดตั้งแต่ปี 1945 ผมจึงใช้ปี 1949 ซึ่งเป็นปีที่ออกเป็นกฎหมาย'),
 text('ko-couples', 'ko', 'South Korea', 'In South Korea, who usually celebrates Christmas together: families or couples?', 'ในเกาหลีใต้ ใครมักฉลองคริสต์มาสด้วยกัน ครอบครัวหรือคู่รัก',
      'Couples', 'คู่รัก',
      'Christmas in Korea is like Valentine’s Day: a big date night. Family holidays in Korea are Seollal and Chuseok.',
      'คริสต์มาสในเกาหลีคล้ายวันวาเลนไทน์ เป็นคืนเดตสำคัญ ส่วนเทศกาลของครอบครัวคือซอลลัลและชูซอก',
      'https://www.koreajoongangdaily.com/news/2024-12-21/why/WHY-Valentines-Day-with-Santa-How-Christmas-became-a-couples-holiday-in-Korea/2205575 | https://daxueconsulting.com/christmas-in-korea/',
      'เป็นภาพรวมของคนหนุ่มสาว บางครอบครัวก็ฉลองด้วยกัน'),
 clues('ko-sebae', 'ko', 'South Korea',
       ['Children do it at Seollal (Korean New Year).', 'They often wear hanbok.', 'They kneel down and bow deeply.',
        'They do it in front of grandparents and parents.', 'Afterwards they get New Year money.'],
       ['เด็ก ๆ ทำในวันซอลลัล (ปีใหม่เกาหลี)', 'มักสวมชุดฮันบก', 'คุกเข่าและโค้งคำนับอย่างนอบน้อม', 'ทำต่อหน้าปู่ย่าตายายและพ่อแม่', 'หลังจากนั้นจะได้เงินปีใหม่'],
       'Sebae (the New Year bow)', 'เซแบ (การคำนับปีใหม่ 세배)',
       'After sebae, elders give good wishes and money (sebaetdon). Then the family eats tteokguk together.', 'หลังเซแบ ผู้ใหญ่จะให้พรและให้เงิน (เซแบตทน) จากนั้นทั้งครอบครัวกินต็อกกุกด้วยกัน',
       'https://www.korea.net/NewsFocus/Culture/view?articleId=132527'),
 # ===================== Chinese (China) =====================
 pic('zh-lion', 'jigsaw', 'zh', 'China', WHAT, 'A lion dance', 'การเชิดสิงโต',
     'People do it at Chinese New Year to scare away bad luck and bring good luck. Interesting fact: lions do not live in China naturally.',
     'ทำในวันตรุษจีนเพื่อไล่สิ่งไม่ดีและเรียกโชคดี น่าสนใจที่สิงโตไม่ใช่สัตว์ที่มีในจีนตามธรรมชาติ',
     'https://amp.scmp.com/magazines/style/news-trends/article/3047386/lunar-new-year-lions-arent-native-china-so-where-did', img('Lion dance at ChaoZhou.jpg', 'Pauloleong2002', 'CC BY-SA 4.0')),
 pic('zh-hongbao', 'fast', 'zh', 'China', SEEN, 'Red envelopes (hongbao, 红包) – with money inside', 'ซองแดง/อั่งเปา (红包) – ข้างในใส่เงิน',
     'Older people give hongbao to children at Chinese New Year. Red is the colour of good luck.', 'ผู้ใหญ่ให้อั่งเปาแก่เด็กในวันตรุษจีน และสีแดงเป็นสีแห่งโชคดี',
     'https://hub.yamaha.com/pianos/p-history/celebrating-lunar-new-year-around-the-world/', img('One yuan red envelope.jpg', 'Kitabc12345', 'CC0'),
     'คำว่า "อั่งเปา" มาจากภาษาจีนแต้จิ๋ว ข้อนี้ยังไม่ได้ค้นยืนยัน'),
 pic('zh-jiaozi', 'fast', 'zh', 'China', SEEN, 'Dumplings (jiaozi, 饺子)', 'เกี๊ยวจีน (เจี่ยวจึ 饺子)',
     'Families in northern China make them together on New Year’s Eve. Their shape looks like old gold money, and sometimes a coin is hidden inside one.',
     'ครอบครัวทางภาคเหนือของจีนช่วยกันทำในคืนส่งท้ายปีเก่า รูปร่างเหมือนก้อนเงินก้อนทองโบราณ และบางครั้งซ่อนเหรียญไว้ข้างในหนึ่งลูก',
     'https://www.chinadaily.com.cn/a/201701/13/WS5a29216da310fcb6fafd3d0b.html | https://www.sbs.com.au/language/chinese/en/article/thought-all-chinese-dumplings-were-the-same-think-again/fhd8v2h98',
     img('Noodlecat - Lee Anne Wong - "Lucky Dumpring Jiao Zi" (6739677033).jpg', 'Edsel Little', 'CC BY-SA 2.0')),
 text('zh-goat', 'zh', 'China', 'Chinese New Year 2027 starts on 6 February. It is the year of which animal?', 'ตรุษจีนปี 2027 ตรงกับ 6 กุมภาพันธ์ เป็นปีนักษัตรสัตว์อะไร',
      'The Goat (also called Sheep or Ram)', 'แพะ/แกะ (ปีมะแม)',
      'The Chinese word 羊 (yáng) can mean goat or sheep, so English books use both names.', 'คำจีน 羊 (หยาง) แปลได้ทั้งแพะและแกะ ตำราภาษาอังกฤษจึงใช้ทั้งสองคำ ส่วนไทยเรียกปีมะแม',
      'https://www.rmg.co.uk/stories/time/lunar-new-year-dates-animals-zodiac | https://www.farmersalmanac.com/when-chinese-new-year',
      'เรื่อง 羊 แปลได้สองแบบเป็นความรู้ทั่วไปของผม'),
 text('zh-apple', 'zh', 'China', 'In China, young people give apples as gifts on Christmas Eve. Why apples?', 'ในจีน วัยรุ่นให้แอปเปิลเป็นของขวัญในคืนคริสต์มาสอีฟ ทำไมต้องเป็นแอปเปิล',
      'Christmas Eve is “Píng’ān yè” (peaceful night) and apple is “píngguǒ” – the words sound alike.', 'คริสต์มาสอีฟภาษาจีนคือ "ผิงอานเย่" (คืนแห่งสันติ) ส่วนแอปเปิลคือ "ผิงกั่ว" ออกเสียงคล้ายกัน',
      'This “peace apple” custom was created in China; it is not a Western tradition. Christmas is not a public holiday in mainland China.',
      'ประเพณี "แอปเปิลแห่งสันติ" เกิดขึ้นในจีนเอง ไม่ได้มาจากตะวันตก และคริสต์มาสไม่ใช่วันหยุดราชการในจีนแผ่นดินใหญ่',
      'https://www.thatsmags.com/china/post/11903/explainer-why-china-celebrates-christmas-with-apples | https://globaltimes.cn/content/833712.shtml'),
 clues('zh-lantern', 'zh', 'China',
       ['It is a Chinese festival.', 'It is on the first full moon of the new lunar year.', 'It is the last day of the Spring Festival.',
        'People eat sweet rice balls (tangyuan) and guess riddles.', 'The streets are full of glowing lanterns.'],
       ['เป็นเทศกาลของจีน', 'ตรงกับคืนพระจันทร์เต็มดวงครั้งแรกของปีใหม่จีน', 'เป็นวันสุดท้ายของเทศกาลตรุษจีน', 'คนกินบัวลอยน้ำขิง (ทังหยวน) และทายปริศนา', 'ถนนเต็มไปด้วยโคมไฟส่องแสง'],
       'The Lantern Festival (Yuánxiāo jié)', 'เทศกาลโคมไฟ (เทศกาลหยวนเซียว)',
       'It is on the 15th day of the first lunar month and is about 2,000 years old. It is not a public holiday in mainland China.',
       'ตรงกับวันที่ 15 เดือนอ้ายตามปฏิทินจีน มีประวัติราว 2,000 ปี แต่ไม่ใช่วันหยุดราชการในจีนแผ่นดินใหญ่',
       'https://english.shanghai.gov.cn/en-KeyDatesAndCustoms/20260122/e6bf3e0801514c808f6b3d1545a88a3c.html | https://studycli.org/chinese-holidays/lantern-festival/'),
]

# billboard faces: Christmas emoji, never flags
FACES = '1F381 2B50 1F98C 2603 1F384 1F385 1F514 1F36A 1F9E6 2744 1F56F 1F36C 1F31F 1F9E3 1F9E4 1F6F7 1F36B 1F3EE 1F9C1 1F382 1F380 1F3B6 1F427 1F98A 1F9F8 1F9C7 26C4 1F936 1F387 1F9E8'.split()

# ---------- self-check ----------
LANGS = ['en', 'fr', 'ru', 'ko', 'zh']
assert len(Q) == 30 and len({q['id'] for q in Q}) == 30
assert Counter(q['lang'] for q in Q) == {l: 6 for l in LANGS}
assert Counter(q['round'] for q in Q) == {'billboard': 10, 'jigsaw': 7, 'clues': 6, 'fast': 7}
assert len(FACES) == len(set(FACES)) == 30 and all((root / f'web/vendor/openmoji/{f}.svg').exists() for f in FACES)
for q in Q:
    assert q['source'].startswith('http'), q['id']
    if q['round'] in ('jigsaw', 'fast'): assert q['image']['license'] and q['image']['author'], q['id']
    if q['round'] == 'clues': assert len(q['clues_en']) == len(q['clues_th']) == 5, q['id']

json.dump(Q, open(root / 'content/fanpan.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
(root / 'web/games/fanpan/data.js').write_text('// Generated by tools/fanpan_content.py — edit there, not here.\n'
    f'export const FACES = {json.dumps(FACES)};\nexport const QUESTIONS = {json.dumps(Q, ensure_ascii=False, indent=1)};\n', encoding='utf-8')
RN = {'billboard': 'คำถามธรรมดา', 'jigsaw': 'จิ๊กซอว์', 'clues': 'คำใบ้ 5 ป้าย', 'fast': 'ดูรูปแวบเดียว'}
LN = {'en': 'อังกฤษ', 'fr': 'ฝรั่งเศส', 'ru': 'รัสเซีย', 'ko': 'เกาหลี', 'zh': 'จีน'}
with open(root / 'content/fanpan-review.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['id', 'รูปแบบ', 'ภาษา', 'ประเทศ (บอกตอนเฉลยเท่านั้น)', 'คำถาม (EN)', 'คำถาม (TH)', 'คำใบ้ 5 ข้อ (EN)', 'คำตอบ (EN)', 'คำตอบ (TH)',
                'โน้ตเฉลย (EN)', 'โน้ตเฉลย (TH)', 'รูป (Commons)', 'ผู้ถ่าย', 'สัญญาอนุญาต', 'แหล่งอ้างอิง', 'หมายเหตุจาก Claude', 'อนุมัติ? (yes/no/edit)'])
    for q in Q:
        im = q.get('image') or {}
        w.writerow([q['id'], RN[q['round']], LN[q['lang']], q['country'], q.get('q_en', ''), q.get('q_th', ''),
                    ' / '.join(f'{i+1}) {c}' for i, c in enumerate(q.get('clues_en', []))), q['a_en'], q['a_th'],
                    q['note_en'], q['note_th'], im.get('page', ''), im.get('author', ''), im.get('license', ''), q['source'], q['check'], ''])
print('OK', len(Q))
