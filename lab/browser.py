"""Selenium acceptance suite. Supply driver paths via the environment."""
import json
import os
import sys
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.edge.service import Service as EdgeService
from .server import system
from portal.models import Booking, Review, User


def browser(name):
    cls, options, service = {
        "Chrome":(webdriver.Chrome, webdriver.ChromeOptions, ChromeService),
        "Edge":(webdriver.Edge, webdriver.EdgeOptions, EdgeService),
        "Firefox":(webdriver.Firefox, webdriver.FirefoxOptions, FirefoxService)}[name]
    opt=options()
    opt.add_argument("-headless" if name=="Firefox" else "--headless=new")
    if os.getenv(name.upper()+"_BIN"):
        opt.binary_location=os.environ[name.upper()+"_BIN"]
    driver = cls(options=opt,service=service(executable_path=os.environ.get(name.upper()+"_DRIVER")))
    driver.implicitly_wait(4)
    return driver


def run(out):
    rows=[]
    def record(id,case,expected,actual):
        rows.append(dict(id=id,case=case,expected=expected,actual=actual,passed=expected==actual))
        (out/"browser.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2))
    with system() as (app,url,http):
        with browser("Chrome") as d:
            d.set_window_size(1240,900)
            def get(path):
                d.get(url+path)
            def fill(path, data):
                get(path)
                for k,v in data.items():
                    element=d.find_element(By.NAME,k)
                    element.clear()
                    element.send_keys(v)
                button=d.find_element(By.CSS_SELECTOR,".sheet button")
                d.execute_script("window.beforeSubmit = true")
                button.click()
                WebDriverWait(d,10).until(lambda driver: driver.execute_script("return !window.beforeSubmit && document.readyState==='complete'"))
            def status(method,path):
                matches=[x[2] for x in http if x[:2]==[method,path]]
                assert matches,(method,path,http[-10:],d.current_url,d.title)
                return matches[-1]
            def body():
                return d.find_element(By.TAG_NAME,"body").text
            def count(model):
                with app.app_context():
                    return model.query.count()
            def login(name):
                fill("/login",dict(username=name,password="Local1234"))
            def logout():
                get("/")
                button=d.find_element(By.CSS_SELECTOR,'form[action="/logout"] button')
                d.execute_script("window.beforeSubmit = true")
                button.click()
                WebDriverWait(d,10).until(lambda driver: driver.execute_script("return !window.beforeSubmit && document.readyState==='complete'"))
            normal=dict(username="citizen",password="Local1234",email="resident@example.test",phone="13800000001")
            changes=[("用户名过短",{"username":"ab"}),("用户名超长",{"username":"a"*21}),("用户名含空格",{"username":"bad name"}),
                     ("密码过短",{"password":"Aa12345"}),("密码缺数字",{"password":"LongLetters"}),("邮箱缺域名",{"email":"abc@"}),
                     ("手机号少一位",{"phone":"1380000000"}),("手机号含字母",{"phone":"1380000000a"})]
            for i,(case,change) in enumerate(changes,1):
                before=count(User)
                fill("/register",normal|change)
                record(f"R{i:02}",case,[422,0,True],[status("POST","/register"),count(User)-before,bool(d.find_elements(By.CSS_SELECTOR,"[role=alert]"))])
            before=count(User)
            fill("/register",normal)
            record("R09","合法注册",[302,1,"/login"],[status("POST","/register"),count(User)-before,urlsplit(d.current_url).path])
            before_repeat = count(User)
            fill("/register",normal)
            record("R10", "重复注册", [409, True, 0],
                   [status("POST", "/register"), "已使用" in body(), count(User) - before_repeat])
            searches=[("",200,"铁路服务"),("铁",200,"铁路服务"),("铁"*50,200,"无匹配结果"),("铁"*51,400,"关键词最多50字"),("%",200,"无匹配结果"),("不存在的名称",200,"无匹配结果")]
            for i,(term,code,message) in enumerate(searches,1):
                get("/services?"+urlencode({"q":term}))
                record("S0"+str(i),f"查询 {len(term)} 字 · {term[:6]}",[code,True],[status("GET","/services"),message in body()])
            get("/services/1/book")
            record("B01","匿名预约",[302,"/login"],[status("GET","/services/1/book"),urlsplit(d.current_url).path])
            login("citizen")
            record("B02","登录后回到原预约页","/services/1/book",urlsplit(d.current_url).path)
            fill("/services/1/book",{"note":""})
            record("B03","说明为空",[422,0],[status("POST","/services/1/book"),count(Booking)])
            get("/services/1/book")
            d.find_element(By.NAME,"note").send_keys("网络中断")
            before=len([x for x in http if x[:2]==["POST","/services/1/book"]])
            d.execute_cdp_cmd("Network.enable",{})
            d.execute_cdp_cmd("Network.emulateNetworkConditions",dict(offline=True,latency=0,downloadThroughput=0,uploadThroughput=0))
            try:
                button=d.find_element(By.CSS_SELECTOR,".sheet button")
                button.click()
                WebDriverWait(d,12).until(lambda driver: driver.execute_script("return document.documentURI").startswith("chrome-error:"))
            finally:
                d.execute_cdp_cmd("Network.emulateNetworkConditions",dict(offline=False,latency=0,downloadThroughput=-1,uploadThroughput=-1))
            after=len([x for x in http if x[:2]==["POST","/services/1/book"]])
            record("B04","提交前断网，服务器收件与数据库增量",[0,0],[after-before,count(Booking)])
            fill("/services/1/book",{"note":"窗口咨询"})
            record("B05","恢复后成功预约",[302,1,True],[status("POST","/services/1/book"),count(Booking),"预约成功" in body()])
            d.save_screenshot(str(out/"booking.png"))
            fill("/services/1/book",{"note":"重复请求"})
            record("B06","重复预约",[409,1],[status("POST","/services/1/book"),count(Booking)])
            logout()
            login("fulluser")
            fill("/services/1/book",{"note":"满额请求"})
            record("B07","末位被占后再预约",[409,1,True],[status("POST","/services/1/book"),count(Booking),"时段已满" in body()])
            logout()
            login("clerk")
            get("/admin")
            button=d.find_element(By.CSS_SELECTOR,'form[action$="/complete"] button')
            d.execute_script("arguments[0].scrollIntoView({block: 'center', behavior: 'instant'})", button)
            d.execute_script("window.beforeSubmit = true")
            button.click()
            WebDriverWait(d,10).until(lambda driver: driver.execute_script("return !window.beforeSubmit && document.readyState==='complete'"))
            logout()
            login("citizen")
            record("F01","履约触发评价邀请",True,"受邀评价" in body())
            fill("/bookings/1/review",{"body":"窗口办理顺畅"})
            record("F02","提交评价并在历史中可见",[302,1,True],[status("POST","/bookings/1/review"),count(Review),"窗口办理顺畅" in body()])
            d.save_screenshot(str(out/"review.png"))
        for name in ["Chrome","Edge","Firefox"]:
            with browser(name) as d:
                d.set_window_size(2100,1350)
                for w,h in [(1920,1080),(1366,768),(375,667)]:
                    get("/")
                    # A same-origin iframe sets the exact CSS viewport, independent of monitor size and browser chrome.
                    d.execute_script("document.body.innerHTML='';let f=document.createElement('iframe');f.style.cssText='border:0;width:'+arguments[0]+'px;height:'+arguments[1]+'px';f.src='/';document.body.append(f)",w,h)
                    d.switch_to.frame(d.find_element(By.TAG_NAME,"iframe"))
                    d.find_element(By.LINK_TEXT,"交通服务").click()
                    d.find_element(By.LINK_TEXT,"铁路服务").click()
                    width,height,scroll=d.execute_script("return [innerWidth,innerHeight,document.documentElement.scrollWidth]")
                    d.find_element(By.LINK_TEXT,"选择预约场次").click()
                    record(f"{name}-{w}",d.capabilities.get("browserVersion"),[w,h,True,"用户登录"],[width,height,scroll<=width,d.find_element(By.TAG_NAME,"h1").text])
                    d.switch_to.default_content()
                if name=="Chrome":
                    get("/")
                    d.save_screenshot(str(out/"catalog.png"))
        (out/"browser-http.json").write_text(json.dumps(http,ensure_ascii=False,indent=1))
    if not all(r["passed"] for r in rows):
        raise AssertionError([r for r in rows if not r["passed"]])


if __name__=="__main__":
    run(Path(sys.argv[1]))
