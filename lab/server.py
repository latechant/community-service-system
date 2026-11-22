"""Isolated test database and WSGI server, bound to loopback."""
import os
import tempfile
import threading
from pathlib import Path
from contextlib import contextmanager
from waitress import create_server
from werkzeug.security import generate_password_hash
from portal import create_app
from portal.data import seed
from portal.models import Service, Slot, User, db


@contextmanager
def system(n=0):
    with tempfile.TemporaryDirectory() as tmp:
        app = create_app({"SECRET_KEY":os.urandom(32),"SQLALCHEMY_DATABASE_URI":"sqlite:///"+str(Path(tmp)/"lab.sqlite")})
        with app.app_context():
            db.create_all()
            seed()
            hashed=generate_password_hash("Local1234")
            for name in ["clerk", "fulluser"]+[f"load{i}" for i in range(n)]:
                db.session.add(User(username=name,email=name+"@example.test",phone="13800000000",password_hash=hashed,admin=name=="clerk"))
            db.session.commit()
            db.session.get(Slot,1).capacity=max(1,n)
            db.session.commit()
        http=[]
        def trace(environ,start):
            def capture(status,headers,exc_info=None):
                if not environ['PATH_INFO'].startswith('/static'):
                    http.append([environ['REQUEST_METHOD'],environ['PATH_INFO'],int(status.split()[0])])
                return start(status,headers,exc_info)
            return app(environ,capture)
        server=create_server(trace,host="127.0.0.1",port=0,threads=12,connection_limit=1000)
        stop=threading.Event()
        def listen():
            while not stop.is_set():
                server.asyncore.loop(timeout=0.1,map=server._map,count=1)
        thread=threading.Thread(target=listen,daemon=True)
        thread.start()
        try:
            yield app,"http://127.0.0.1:"+str(server.effective_port),http
        finally:
            stop.set()
            thread.join()
            server.task_dispatcher.shutdown()
            server.asyncore.close_all(map=server._map)
            with app.app_context():
                db.engine.dispose()
