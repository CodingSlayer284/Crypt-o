import os
import unicodedata
from dotenv import load_dotenv
from flask import Flask, render_template, request, session, redirect
from jinja2 import TemplateNotFound
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"] 
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=400)
app.config["SESSION_REFRESH_EACH_REQUEST"] = True


@app.before_request
def session_permanante():
     session.permanent = True

def normaliser(texte):
    if not texte:
        return ""
    texte = texte.strip().lower()
    texte = unicodedata.normalize("NFD", texte)
    texte = "".join(c for c in texte if unicodedata.category(c) != "Mn")
    return " ".join(texte.split())

@app.route("/start", methods=["GET", "POST"])
def nom():
    if request.method == "POST":
        nom = request.form.get('name')
        session['nom'] = nom
        session['connected'] = True
        return redirect("/discover")
    if session.get('connected'):
        return redirect('/discover')
    return render_template("start.html")

@app.route("/discover", methods=["GET", "POST"])
def discover():
    if session.get('jouable'):
               return redirect("/play")
    if not session.get('connected'):
               return redirect('/')
    if session.get('connected') and not session.get('jouable'):
         if request.method == "POST" and "startG" in request.form:
                session['jouable'] = True
                return redirect("/play")
    return render_template("discover.html", nom=session.get('nom'), jouable=session.get('jouable'))
    
        
    

@app.route("/play")
def play():
    if session.get("jouable") and not session.get("quete"):
        return render_template("play.html", nom=session.get('nom'))
    if session.get("quete"):
        return redirect("/quetes")
    if not session.get("jouable"):
        return redirect("/")

@app.route("/quetes", methods=["GET", "POST"])
def quest1():
    afficher_message_q3 = False
    afficher_message_q5 = False
    inventaire = session.get("inventaire", [])
    inventaire.append("Vert")
    session['inventaire'] = inventaire
    if session.get("jouable"):
        if request.method == "POST" and "deco" in request.form:
            session.clear()
            return redirect("/")
        if request.args.get("rep") == "q3" and session.get('recompense-possible3'):
             afficher_message_q3 = True
        if request.method == "POST" and "okay" in request.form:
             afficher_message_q3 = False
             session.pop('recompense-possible3')
             inventaire.append("Bleu")
             session['inventaire'] = inventaire
             return redirect('/')
        if request.args.get("rep") == "q5" and session.get('recompense-possible5'):
                     afficher_message_q5 = True
        if request.method == "POST" and "okay2" in request.form:
               afficher_message_q5 = False
               session.pop('recompense-possible5')
               inventaire.append("Jaune")
               session['inventaire'] = inventaire
               return redirect('/')
        if request.method == "POST" and "vert" in request.form:
             session['theme'] = "vert"
             return redirect("/")
        if request.method == "POST" and "bleu" in request.form and session.get('quete') >= 4:
             session['theme'] = "bleu"
             return redirect("/")
        if request.method == "POST" and "jaune" in request.form and session.get('quete') >= 6:
                     session['theme'] = "jaune"
                     return redirect("/")
        if not session.get('quete'):
             session['quete'] = 1
        message_quete = f"Tu es niveau {session['quete'] - 1}, ta {session['quete']}e quête t'attend !"
        if session.get('quete') == 1:
             message_quete = f"Ta première quête t'attends, envole toi !"
        return render_template("quetes.html", nom=session.get('nom'), niveau=session.get('quete') -1, msgq=message_quete, rec_q3=afficher_message_q3, rec_q5=afficher_message_q5, inventaire=session.get('inventaire'), theme=session.get('theme'))
    else:
            return redirect("/")

@app.route("/quete-1", methods=["GET", "POST"])
def quete1():
     correct_resp = os.getenv("Q1")
     resp = request.form.get("rep")
     if session.get('quete') is None or session.get('quete') > 1:
          return redirect("/")
     else:
        if request.method == "POST":
          session['fauxq1'] = False
          if normaliser(correct_resp) in normaliser(resp) :
               session['quete'] = 2
               session['fauxq1'] = False
               session['correctq1'] = True
               session['theme'] = "vert"
          else:
               session['fauxq1'] = True
               return redirect("/quete-1")
        return render_template("quete-1.html", faux=session.get('fauxq1'), resp=resp, correct=session.get('correctq1'), name=session.get("nom"))

@app.route("/quete-2", methods=["GET", "POST"])
def quete2():
     correct_resp2 = os.getenv("Q2")
     resp2 = request.form.get("rep")
     if session.get('quete') != 2:
          return redirect("/")
     else:
        if request.method == "POST":
          session['fauxq2'] = False
          if correct_resp2 in resp2:
               session['quete'] = 3
               session['fauxq2'] = False
               session['correctq2'] = True
          else:
               session['fauxq2'] = True
               return redirect("/quete-2")
        return render_template("quete-2.html", faux=session.get('fauxq2'), resp=resp2, correct=session.get('correctq2'), name=session.get("nom"))

@app.route("/quete-3", methods=["GET", "POST"])
def quete3():
     maintenant = datetime.now(ZoneInfo("Europe/Paris"))
     heure = maintenant.hour
     correct_resp3 = os.getenv("Q3")
     q3 = os.getenv("QUESTION3")
     resp3 = request.form.get("rep")
     if session.get('quete') != 3:
          return redirect("/")
     else:
        if request.method == "POST":
          session['fauxq3'] = False
          if resp3 == correct_resp3:
               session['quete'] = 4
               session['fauxq3'] = False
               session['correctq3'] = True
               session['recompense-possible3'] = True
          else:
               session['fauxq3'] = True
               return redirect("/quete-3")
        return render_template("quete-3.html", faux=session.get('fauxq3'), resp=resp3, correct=session.get('correctq3'), name=session.get("nom"), heure=heure, q3=q3)

@app.route("/quete-4", methods=["GET", "POST"])
def quete4():
     correct_resp4 = os.getenv("Q4")
     resp4 = request.form.get("rep")
     if session.get('quete') != 4:
          return redirect("/")
     else:
        if request.method == "POST":
          session['fauxq4'] = False
          if resp4 == correct_resp4:
               session['quete'] = 5
               session['fauxq4'] = False
               session['correctq4'] = True
          else:
               session['fauxq4'] = True
               return redirect("/quete-4")
        return render_template("quete-4.html", faux=session.get('fauxq4'), resp=resp4, correct=session.get('correctq4'), name=session.get("nom"), theme=session.get('theme'))

@app.route("/quete-5", methods=["GET", "POST"])
def quete5():
     correct_resp5 = os.getenv("Q5")
     resp5 = request.form.get("rep")
     if session.get('quete') != 5:
          return redirect("/")
     else:
        if request.method == "POST":
          session['fauxq5'] = False
          if normaliser(correct_resp5) in normaliser(resp5):
               session['quete'] = 6
               session['fauxq5'] = False
               session['correctq5'] = True
               session['recompense-possible5'] = True
          else:
               session['fauxq5'] = True
               return redirect("/quete-5")
        return render_template("quete-5.html", faux=session.get('fauxq5'), resp=resp5, correct=session.get('correctq5'), name=session.get("nom"), theme=session.get('theme'))
     
@app.route("/")
def index():
    if session.get('jouable'):
        return redirect('/discover')
    else:
        return render_template("index.html")
@app.route("/set_theme")
def maison():
     return redirect("/")

@app.route("/<path:page>")
def afficher(page):
    try:
        return render_template(f'{page}.html')
    except TemplateNotFound:
        return render_template("404.html", theme=session.get('theme')), 404

if __name__ == "__main__":
    app.run(debug=True)