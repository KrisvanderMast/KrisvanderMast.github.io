"""Event cards: city-scene backdrop (images\\scenes), event logos on panels, title, subtitle and a place pill.

  python _maintenance\\scripts\\event_cards.py          render the cards and point the matching posts at them

Posts are matched on the date prefix of their file name. Only posts that still use a generic
images\\topics card or an earlier event card are touched. Needs the helpers of make_cards.py (same folder).
"""
import glob
import os
import re
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
import make_cards as mc  # noqa: E402

W, H, SS, WHITE, SOFT = mc.W, mc.H, mc.SS, mc.WHITE, mc.SOFT
REPO = mc.REPO
DARK = (30, 30, 36)
NAVY = (9, 27, 104)
BLACK = (0, 0, 0)

# square logos that get a taller slot on the card
TALL_LOGO = {"adriatics-tech-summit-2026", "ams-delhi-2022", "poweraddicts-powertalk-leuven-2022"}

# cards that also get a round microphone icon next to the place pill
BADGE = {"cloudbrew-2019", "codecamp-romania-2018", "azure-day-poland-2018", "azure-day-poland-2019", "azure-low-lands-2019",
         "tech-summit-frankfurt-2018", "basta-spring-2018", "basta-spring-2017", "techdays-nl-2017", "azure-day-poland-north-2016", "gwab-genk-2014", "webmatrix-2-hasselt-2012", "webcamps-brussels-2012", "webcamps-brussels-2011", "webmatrix-evening-school-2011", "microsoft-live-meeting-orchard-2011", "feweb10-azug-2010", "visug-pimp-without-silverlight-2010", "lebdev-beirut-2010", "espc-2024", "techdays-nl-2015", "cloudbrew-2026", "global-ai-bootcamp-2023", "azure-saturday-cologne-2019", "devdays-europe-2022", "ams-berlin-2022", "poweraddicts-powertalk-leuven-2022", "ams-delhi-2022", "team4talent-2023", "adriatics-tech-summit-2026", "microsoft-webcamps-2012", "iglooconf-2018", "webnextconf-2015", "techorama-2016", "techdays-nl-2016-announce", "techdays-nl-2016", "ms-cloud-summit-2017", "basta-2017", "community-day-2011"}

# cards that also get a round clipboard icon: events I helped organise
ORGANIZER = {"cloudbrew-2014", "cloudbrew-2015", "cloudbrew-2016", "cloudbrew-2017", "cloudbrew-2018", "cloudbrew-2019", "cloudbrew-2022", "cloudbrew-2023", "cloudbrew-2024", "cloudbrew-2025", "cloudbrew-2026", "global-azure-bootcamp-2018", "global-ai-bootcamp-2023", "azug-in-person-2022", "azug-brady-gaster-2012"}

# (post date prefixes, output name, scene | None, [(logo, panel colour)], title lines, subtitle, place, fallback colour for scene=None)
EVENTS = [
    (["2006-11-06"], "teched-2006-arrival", "barcelona", [("teched-2006.png", BLACK)], ["TechEd 2006"], "Arrival", "Barcelona, Spain", None),
    (["2006-11-07"], "teched-2006-day1", "barcelona", [("teched-2006.png", BLACK)], ["TechEd 2006"], "The first day of sessions", "Barcelona, Spain", None),
    (["2006-11-09"], "teched-2006-day2", "barcelona", [("teched-2006.png", BLACK)], ["TechEd 2006"], "Second day", "Barcelona, Spain", None),
    (["2008-04-12"], "mvp-summit-2008-prep", "seattle", [("MVP_Logo_Horizontal_Preferred_Cyan300_CMYK_72ppi.png", WHITE)], ["MVP Summit", "2008"], "Getting ready", "Seattle, USA", None),
    (["2008-04-13"], "mvp-summit-2008-arrival", "seattle", [("MVP_Logo_Horizontal_Preferred_Cyan300_CMYK_72ppi.png", WHITE)], ["MVP Summit", "2008"], "We arrived in Seattle", "Seattle, USA", None),
    (["2011-03-04"], "mvp-summit-2011", "seattle", [("MVP_Logo_Horizontal_Preferred_Cyan300_CMYK_72ppi.png", WHITE)], ["MVP Summit", "2011"], "Back from the summit", "Seattle, USA", None),
    (["2018-03-13"], "mvp-summit-2018", "seattle", [("MVP_Logo_Horizontal_Preferred_Cyan300_CMYK_72ppi.png", WHITE)], ["MVP Summit", "2018"], "Back from the summit", "Washington, USA", None),
    (["2009-02-11"], "techdays-belgium-2009", "antwerp", [], ["Techdays", "Belgium 2009"], "Coming to Antwerp", "Antwerp, Belgium", None),
    (["2011-05-31"], "techdays-belgium-2011", "antwerp", [], ["Techdays", "Belgium 2011"], "Videos online", "Antwerp, Belgium", None),
    (["2011-11-21"], "techdays-belgium-2012-save", "antwerp", [("techdays-belgium.png", WHITE)], ["Techdays", "Belgium 2012"], "Save the date", "Antwerp, Belgium", None),
    (["2011-12-24"], "techdays-belgium-2012-sessions", "antwerp", [("techdays-belgium.png", WHITE)], ["Techdays", "Belgium 2012"], "The sessions I look forward to", "Antwerp, Belgium", None),
    (["2012-03-09"], "techdays-belgium-2012-online", "antwerp", [("techdays-belgium.png", WHITE)], ["Techdays", "Belgium 2012"], "All sessions online", "Antwerp, Belgium", None),
    (["2009-12-04"], "scott-guthrie-belgium", "brussels", [], ["Scott Guthrie", "in Belgium"], "An afternoon at Kinepolis", "Brussels, Belgium", None),
    (["2013-05-27"], "community-day-2013", "mechelen", [("community-day-belgium.png", WHITE)], ["Community Day", "2013"], "Coming up", "Mechelen, Belgium", None),
    (["2007-06-11"], "community-day-2007", None, [], ["Community Day", "2007"], "Belgian user groups together", "Belgium", (0, 128, 117)),
    (["2008-05-20"], "community-day-2008-announce", "keerbergen", [], ["Community Day", "2008"], "June 26th", "Keerbergen, Belgium", None),
    (["2008-06-29"], "community-day-2008", "keerbergen", [], ["Community Day", "2008"], "Was a blast", "Keerbergen, Belgium", None),
    (["2009-04-17"], "community-day-2009", "mechelen", [], ["Community Day", "2009"], "A full blown day", "Mechelen, Belgium", None),
    (["2010-06-23"], "community-day-2010-prep", "mechelen", [], ["Community Day", "2010"], "I'm going", "Mechelen, Belgium", None),
    (["2010-06-24"], "community-day-2010", "mechelen", [], ["Community Day", "2010"], "Was a blast", "Mechelen, Belgium", None),
    (["2011-06-16"], "community-day-2011", "mechelen", [], ["Community Day", "2011"], "The fifth edition", "Mechelen, Belgium", None),
    (["2012-05-09"], "community-day-2012-prep", "mechelen", [], ["Community Day", "2012"], "I just registered", "Mechelen, Belgium", None),
    (["2012-06-22"], "community-day-2012", "mechelen", [], ["Community Day", "2012"], "Recap", "Mechelen, Belgium", None),
    (["2015-09-20"], "webnextconf-2015", "milan", [("webnextconf.png", WHITE)], ["WebNextConf", "2015"], "Talking about gulp.js", "Milan, Italy", None),
    (["2016-05-09"], "techorama-2016", "mechelen", [("techorama.png", WHITE)], ["Techorama", "2016"], "Speaking about Meteor.js", "Mechelen, Belgium", None),
    (["2016-09-14"], "techdays-nl-2016-announce", "amsterdam", [("techdays-nl.png", WHITE)], ["Tech Days NL", "2016"], "Speaking about Azure Web Jobs", "Amsterdam, Netherlands", None),
    (["2016-10-04"], "techdays-nl-2016", "amsterdam", [("techdays-nl.png", WHITE)], ["Tech Days NL", "2016"], "Speaking about Azure Web Jobs", "Amsterdam, Netherlands", None),
    (["2016-12-19"], "ms-cloud-summit-2017", "paris", [("ms-cloud-summit-paris.png", WHITE)], ["MS Cloud Summit", "Paris 2017"], "Speaking about Azure Functions", "Paris, France", None),
    (["2017-01-02"], "basta-2017", "frankfurt", [("basta.png", WHITE)], ["Basta!", "Spring 2017"], "Speaking about Visual Studio Code", "Frankfurt, Germany", None),
    (["2017-11-29"], "cloudbrew-2017", "mechelen", [("cloudbrew.png", NAVY)], ["CloudBrew", "2017"], "Our fifth edition", "Mechelen, Belgium", None),
    (["2018-01-30"], "iglooconf-2018", "helsinki", [("iglooconf.png", BLACK)], ["Iglooconf", "2018"], "Microsoft Bot Framework", "Helsinki, Finland", None),
    (["2018-04-24"], "global-azure-bootcamp-2018", "temse", [("global-azure-bootcamp.png", WHITE), ("azug.png", WHITE)], ["Global Azure", "Bootcamp 2018"], "Belgian edition", "Temse, Belgium", None),
    (["2022-05-10"], "azug-in-person-2022", "leuven", [("azug.png", WHITE)], ["First in-person", "azug event"], "After a long time of virtual events", "Leuven, Belgium", None),
    (["2018-11-11"], "codecamp-romania-2018", "bucharest", [("codecamp-romania.png", (17, 17, 17))], ["CODECAMP", "Romania 2018"], "The good, the bad and the unexpected", "Bucharest, Romania", None),
    (["2018-03-23"], "azure-day-poland-2018", "warsaw", [("azureday-logo-white.png", NAVY)], ["Azure Day", "Poland 2018"], "Bot Framework and cognitive services", "Warsaw, Poland", None),
    (["2019-03-29"], "azure-day-poland-2019", "warsaw", [("azureday-logo-white.png", NAVY)], ["Azure Day", "Poland 2019"], "A revisit to the Azure App Service", "Warsaw, Poland", None),
    (["2019-01-26"], "azure-low-lands-2019", "rotterdam", [("azure-low-lands-2019-a.png", (25, 35, 70))], ["Azure Low Lands", "2019"], "Chatbots with Bot Builder v4", "Rotterdam, Netherlands", None),
    (["2018-02-22"], "tech-summit-frankfurt-2018", "frankfurt", [], ["Microsoft Tech Summit", "Frankfurt 2018"], "Build and manage your applications on Azure", "Frankfurt, Germany", None),
    (["2018-02-21"], "basta-spring-2018", "frankfurt", [("basta.png", WHITE)], ["Basta!", "Spring 2018"], "Serverless on Azure", "Frankfurt, Germany", None),
    (["2017-02-28"], "basta-spring-2017", "frankfurt", [("basta.png", WHITE)], ["Basta!", "Spring 2017"], "Visual Studio Code", "Frankfurt, Germany", None),
    (["2016-10-03"], "azure-day-poland-north-2016", "gdynia", [("azureday-logo-white.png", NAVY)], ["Azure Day", "Poland North 2016"], "Azure Web Jobs", "Gdynia, Poland", None),
    (["2014-03-30"], "gwab-genk-2014", "genk", [], ["Global Windows Azure", "Bootcamp 2014"], "Visual Studio Online", "Genk, Belgium", None),
    (["2013-09-14"], "antwerp-night-run-2013", "rivierenhof", [], ["Antwerp", "Night Run 2013"], "9 km in the dark with headlights", "Rivierenhof, Antwerp", None),
    (["2012-09-28"], "webmatrix-2-hasselt-2012", "hasselt", [], ["WebMatrix 2", "Microsoft WebCafe"], "PHL Hasselt, 10 minute sessions", "Hasselt, Belgium", None),
    (["2012-09-26-azug"], "azug-brady-gaster-2012", "mechelen", [("azug.png", WHITE)], ["AZUG event", "Brady Gaster"], "Windows Azure Web Sites", "Mechelen, Belgium", None),
    (["2006-05-27-hello"], "hello-world-2006", "globe-earth-night", [], ["Hello,", "world!"], "My very first post", "", None),
    (["2012-09-19"], "dublin-datacenter-2012", "dublin", [("azug.png", WHITE)], ["Dublin", "Datacenter"], "A visit with the azug posse", "Dublin, Ireland", None),
    (["2009-03-31-irsquove"], "asp-insider-2009", None, [("aspinsiders-2009.png", WHITE)], ["I've become an", "ASP Insider"], "Welcomed into the ASPInsiders crew", "", (36, 41, 47)),
    (["2010-12-09"], "feweb10-azug-2010", None, [("azug.png", WHITE)], ["Feweb10"], "What is Azug", "Belgium", (22, 40, 100)),
    (["2010-05-04"], "visug-pimp-without-silverlight-2010", None, [("silverlight.png", WHITE), ("aspnet-mvc.png", WHITE), ("jquery.png", WHITE)], ["Being a pimp", "without Silverlight"], "ASP.NET MVC 2 and jQuery for Visug", "Visug, Belgium", (30, 120, 190)),
    (["2010-04-08"], "lebdev-beirut-2010", "beirut", [], ["Lebdev", "ASP.NET MVC 2"], "My first foreign talk", "Beirut, Lebanon", None),
    (["2011-11-10"], "microsoft-live-meeting-orchard-2011", None, [], ["Orchard CMS", "Live Meeting"], "The new CMS in town", "Microsoft, online", (45, 45, 45)),
    (["2011-11-30"], "webmatrix-evening-school-2011", None, [], ["WebMatrix", "Evening School"], "My first talk for adult students", "Evening school for adults", (101, 54, 213)),
    (["2012-02-06"], "webcamps-brussels-2012", "brussels", [("microsoft-webcamps-2012.png", (45, 45, 45))], ["Microsoft", "WebCamps 2012"], "Goodbye Internet Explorer 6", "Brussels, Belgium", None),
    (["2011-12-05"], "webcamps-brussels-2011", "brussels", [("microsoft-webcamps-2012.png", (45, 45, 45))], ["Microsoft", "WebCamps 2011"], "Practical HTML5", "Brussels, Belgium", None),
    (["2017-11-06"], "techdays-nl-2017", "amsterdam", [], ["Tech Days NL", "2017"], "Visual Studio Code, now on YouTube", "Amsterdam, Netherlands", None),
    (["2016-04-13"], "azug-facebook", None, [("azug.png", WHITE)], ["azug is also", "on Facebook"], "Belgian Azure User Group", "Belgium", (22, 40, 100)),
    (["2006-12-11"], "visug-exceptions-logging", None, [("visug.png", WHITE)], ["Visug meeting", "Exceptions & logging"], "An open discussion", "Belgium", (30, 120, 190)),
    (["2006-12-22"], "visug-geek-dinner", "antwerp", [("visug.png", WHITE)], ["Visug", "Geek Dinner"], "Twelve geeks, one dinner", "Antwerp, Belgium", None),
    (["2007-01-22"], "scott-guthrie-visug", "mechelen", [("visug.png", WHITE)], ["Scott Guthrie", "comes to Belgium"], "Visug and Microsoft Belux", "Mechelen, Belgium", None),
    (["2012-10-16"], "build-2012-live", None, [("build.png", DARK)], ["BUILD 2012", "Live stream"], "Watching together", "Zaventem, Belgium", (40, 40, 52)),
    (["2014-04-06"], "build-2014-videos", None, [("build.png", DARK)], ["Build 2014", "Videos online"], "Plenty to watch", "", (40, 40, 52)),
    (["2024-12-05"], "espc-2024", "stockholm", [("espc-2024.png", WHITE)], ["ESPC", "Stockholm 2024"], "Embracing Agile Documentation", "Stockholm, Sweden", None),
    (["2015-05-28"], "techdays-nl-2015", "the-hague", [("techdays-nl-2015.png", WHITE)], ["Tech Days NL", "2015"], "Testing web apps with Remote IE and F12", "The Hague, Netherlands", None),
        (["2014-11-30"], "cloudbrew-2014", "lubbeek", [("cloudbrew.png", NAVY)], ["CloudBrew", "2014"], "A full day of Azure at a brewery", "Lubbeek, Belgium", None),
    (["2015-11-29"], "cloudbrew-2015", "lubbeek", [("cloudbrew.png", NAVY)], ["CloudBrew", "2015"], "Two tracks and a brewery tour", "Lubbeek, Belgium", None),
    (["2016-12-04"], "cloudbrew-2016", "mechelen", [("cloudbrew.png", NAVY)], ["CloudBrew", "2016"], "Our first edition at Lamot", "Mechelen, Belgium", None),
    (["2018-10-14"], "cloudbrew-2018", "mechelen", [("cloudbrew.png", NAVY)], ["CloudBrew", "2018"], "Our first two-day edition", "Mechelen, Belgium", None),
    (["2019-12-15"], "cloudbrew-2019", "mechelen", [("cloudbrew.png", NAVY)], ["CloudBrew", "2019"], "Organizer and speaker", "Mechelen, Belgium", None),
    (["2022-11-20"], "cloudbrew-2022", "mechelen", [("cloudbrew.png", NAVY)], ["CloudBrew", "2022"], "Back after three years", "Mechelen, Belgium", None),
    (["2023-12-09"], "cloudbrew-2023", "mechelen", [("cloudbrew.png", NAVY)], ["CloudBrew", "2023"], "Two days of Azure", "Mechelen, Belgium", None),
    (["2024-12-14"], "cloudbrew-2024", "mechelen", [("cloudbrew.png", NAVY)], ["CloudBrew", "2024"], "Two days of Azure", "Mechelen, Belgium", None),
    (["2025-12-13"], "cloudbrew-2025", "mechelen", [("cloudbrew.png", NAVY)], ["CloudBrew", "2025"], "Two days of Azure", "Mechelen, Belgium", None),
    (["2026-12-14"], "cloudbrew-2026", "mechelen", [("cloudbrew.png", NAVY)], ["CloudBrew", "2026"], "Organizer and speaker", "Mechelen, Belgium", None),
        (["2023-03-04"], "global-ai-bootcamp-2023", "mechelen", [("global-ai-bootcamp-2023.png", WHITE)], ["Global AI", "Bootcamp 2023"], "Belgian chapter", "Mechelen, Belgium", None),
    (["2019-12-08"], "azure-saturday-cologne-2019", "cologne", [("azure-saturday-cologne-2019.png", WHITE)], ["Azure Saturday", "Cologne 2019"], "", "Cologne, Germany", None),
    (["2022-04-27"], "devdays-europe-2022", "vilnius", [("devdays-europe-2022.png", WHITE)], ["DevDays", "Europe 2022"], "", "Vilnius, Lithuania (online)", None),
    (["2022-05-19"], "ams-berlin-2022", "berlin", [("ams-berlin-2022.png", WHITE)], ["aMS Berlin", "2022"], "Power to the Virtual Agents", "Berlin, Germany (online)", None),
    (["2022-06-24"], "poweraddicts-powertalk-leuven-2022", "leuven", [("poweraddicts-powertalk-leuven-2022.png", WHITE)], ["Belgian PowerAddicts", "PowerTalk"], "Power Virtual Agents technical preview", "Leuven, Belgium", None),
    (["2022-06-25"], "ams-delhi-2022", "delhi", [("ams-delhi-2022.png", WHITE)], ["aMS Delhi", "2022"], "Power Virtual Agents technical preview", "Delhi, India (online)", None),
    (["2023-05-10"], "team4talent-2023", "breda", [("team4talent-2023.png", (29, 39, 48))], ["Team4Talent", ".NET event"], "", "Breda, Netherlands", None),
    (["2026-04-04-spoke"], "adriatics-tech-summit-2026", "sarajevo", [("adriatics-tech-summit.png", (101, 54, 213))], ["Adriatics Tech", "Summit 2026"], "Multi-Agent Systems and Semantic Kernel", "Sarajevo, Bosnia and Herzegovina", None),
    (["2012-04-12"], "microsoft-webcamps-2012", "utrecht", [("microsoft-webcamps-2012.png", (45, 45, 45))], ["Microsoft", "WebCamps 2012"], "", "Utrecht, Netherlands", None),
]


def render(name, scene, logos, lines, subtitle, place, fallback):
    if scene:
        src = Image.open(os.path.join(mc.IMAGES, "scenes", scene + ".jpg")).convert("RGB")
        ch = round(src.width * H / W)
        y0 = min(src.height - ch, 90)
        card = src.crop((0, y0, src.width, y0 + ch)).resize((W * SS, H * SS), Image.LANCZOS).convert("RGBA")
        shade = Image.new("RGBA", card.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(shade)
        for x in range(0, 780 * SS, 4):
            sd.rectangle([x, 0, x + 4, H * SS], fill=(8, 12, 40, int(150 * (1 - x / (780 * SS)))))
        card.alpha_composite(shade)
        pill_color = (40, 50, 140)
    else:
        card = mc.Image.new("RGBA", (W * SS, H * SS), fallback + (255,))
        top = mc.Image.new("RGBA", card.size, (255, 255, 255, 0))
        ImageDraw.Draw(top).ellipse([760 * SS, -260 * SS, 1460 * SS, 440 * SS], fill=(255, 255, 255, 22))
        ImageDraw.Draw(top).ellipse([880 * SS, 300 * SS, 1380 * SS, 800 * SS], fill=(255, 255, 255, 16))
        card.alpha_composite(top)
        pill_color = tuple(int(c * 0.8) for c in fallback)
    d = ImageDraw.Draw(card)
    y = 50
    x = 100
    many = len(logos) > 1
    row_h = 0
    for lg, panel in logos:
        tall = 140 if not many and name in TALL_LOGO else 130
        im = mc.fit(mc.load(lg), 230 if many else 400, 110 if many else tall, max_up=5)
        pw, ph = im.width // SS + 48, im.height // SS + 36
        d.rounded_rectangle([x * SS, y * SS, (x + pw) * SS, (y + ph) * SS], radius=22 * SS, fill=panel + (255,))
        card.alpha_composite(im, (x * SS + 24 * SS, y * SS + 18 * SS))
        if many:
            x += pw + 16
            row_h = max(row_h, ph)
        else:
            y += ph + 14
    if many:
        y += row_h + 14
    size = 70
    while max(mc.font("segoeuib.ttf", size).getlength(l) for l in lines) > 640 * SS:
        size -= 4
    y = max(y + 24, 250 if logos else 190)
    for line in lines:
        d.text((100 * SS, y * SS), line, font=mc.font("segoeuib.ttf", size), fill=WHITE)
        y += int(size * 1.2)
    sub_size = 30
    while mc.font("segoeui.ttf", sub_size).getlength(subtitle) > 640 * SS:
        sub_size -= 2
    d.text((102 * SS, (y + 6) * SS), subtitle, font=mc.font("segoeui.ttf", sub_size), fill=SOFT)
    if place:
        p = mc.pill(place, color=pill_color)
        card.alpha_composite(p, (100 * SS, (H - 70) * SS - p.height))
        icons = []
        if name in BADGE:
            icons.append(mc.mic_badge_image)
        if name in ORGANIZER:
            icons.append(mc.organizer_badge_image)
        ix = 100 * SS + p.width + 14 * SS
        for make in icons:
            b = make(pill_color, p.height // SS)
            card.alpha_composite(b, (ix, (H - 70) * SS - p.height))
            ix += b.width + 12 * SS
    mc.save(card, name + ("-card.jpg" if scene else "-card.png"))


def retarget(prefixes, name, alt, ext):
    n = 0
    for pre in prefixes:
        for p in glob.glob(os.path.join(REPO, "_posts", pre + "-*")):
            t = open(p, encoding="utf-8", newline="").read()
            new, c = re.subn(r"(image:\r?\n  path: )/images/(?:(?:topics|posts)/[^\r\n]+|[^\r\n/]+-card\.(?:png|jpg))(\r?\n  alt: )\"[^\"]*\"",
                             lambda m: m.group(1) + "/images/" + name + "-card." + ext + m.group(2) + '"' + alt + '"', t, count=1)
            if c:
                open(p, "w", encoding="utf-8", newline="").write(new)
                n += 1
            else:
                print("  skipped (no generic topic image):", os.path.basename(p))
    return n


def main():
    total = 0
    for prefixes, name, scene, logos, lines, subtitle, place, fallback in EVENTS:
        render(name, scene, logos, lines, subtitle, place, fallback)
        alt = " ".join(lines) + (" - " + subtitle if subtitle else "") + (", " + place if place else "")
        total += retarget(prefixes, name, alt, "jpg" if scene else "png")
    print("posts updated:", total)


if __name__ == "__main__":
    main()
