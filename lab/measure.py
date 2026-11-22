import subprocess
import sys
from pathlib import Path
import json
import time
from .server import system
from portal.models import Booking, User


def main(out):
    with system(200) as (app,url,http):
        for n in [50,100,200]:
            from portal.models import db
            with app.app_context():
                Booking.query.delete()
                db.session.commit()
                codec=app.session_interface.get_signing_serializer(app)
                cookies=[codec.dumps({"_user_id":str(User.query.filter_by(username=f"load{i}").one().id),"_fresh":True}) for i in range(n)]
            target=out/f"load-{n}.json"
            subprocess.run([sys.executable,"-m","lab.worker",url,str(n),str(target)],input=json.dumps(cookies),text=True,check=True)
            with app.app_context():
                actual=Booking.query.count()
            data=json.loads(target.read_text())
            data["persisted"]=actual
            target.write_text(json.dumps(data,ensure_ascii=False,indent=2))
            print(n, data, flush=True)


if __name__=="__main__":
    main(Path(sys.argv[1]))
