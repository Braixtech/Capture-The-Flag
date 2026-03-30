import os
from flask import Flask, render_template, redirect, url_for, flash, request, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_bcrypt import Bcrypt
from datetime import datetime
import secrets
from functools import wraps

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or secrets.token_hex(32)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///horcrux.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# ==================== DATABASE MODELS ====================
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    house = db.Column(db.String(50), default='Hufflepuff')
    tokens = db.Column(db.Integer, default=5)
    points = db.Column(db.Integer, default=0)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
    
    def check_password(self, password):
        return bcrypt.check_password_hash(self.password_hash, password)

class Challenge(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    difficulty = db.Column(db.String(20), nullable=False)
    description = db.Column(db.Text, nullable=False)
    points = db.Column(db.Integer, nullable=False)
    flag = db.Column(db.String(200), nullable=False)
    file_path = db.Column(db.String(500))
    hint1 = db.Column(db.String(500))
    hint2 = db.Column(db.String(500))
    hint3 = db.Column(db.String(500))
    hint1_cost = db.Column(db.Integer, default=5)
    hint2_cost = db.Column(db.Integer, default=10)
    hint3_cost = db.Column(db.Integer, default=20)
    solves = db.Column(db.Integer, default=0)
    visible = db.Column(db.Boolean, default=True)
    order_num = db.Column(db.Integer, default=0)

class UserChallenge(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    challenge_id = db.Column(db.Integer, db.ForeignKey('challenge.id'))
    solved = db.Column(db.Boolean, default=False)
    solved_at = db.Column(db.DateTime)
    attempts = db.Column(db.Integer, default=0)

class HintPurchase(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    challenge_id = db.Column(db.Integer, db.ForeignKey('challenge.id'))
    hint_level = db.Column(db.Integer)
    purchased_at = db.Column(db.DateTime, default=datetime.utcnow)

class Spell(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    spell_name = db.Column(db.String(100))
    incantation = db.Column(db.String(100))
    description = db.Column(db.Text)
    discovered_by = db.Column(db.String(100))

class DiaryUser(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100))
    password = db.Column(db.String(100))
    role = db.Column(db.String(50))

class Fragment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    flag = db.Column(db.String(200))
    fragment = db.Column(db.Text)
    horcrux_name = db.Column(db.String(100))

class DarkArtifact(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    artifact_name = db.Column(db.String(200))
    location = db.Column(db.String(200))
    power_level = db.Column(db.String(50))
    description = db.Column(db.Text)
    flag = db.Column(db.String(200))

class Horcrux(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200))
    location = db.Column(db.String(200))
    created_by = db.Column(db.String(200))
    destruction_method = db.Column(db.Text)
    flag = db.Column(db.String(200))

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ==================== DECORATORS ====================
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('You need admin privileges to access this page.', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# ==================== ROUTES ====================
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        house = request.form.get('house', 'Hufflepuff')
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists!', 'danger')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered!', 'danger')
            return redirect(url_for('register'))
        
        user = User(username=username, email=email, house=house)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('❌ Invalid credentials. Ibrahim I. FWSD-B2025! rejects your attempt.', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    solved = UserChallenge.query.filter_by(user_id=current_user.id, solved=True).count()
    total_points = current_user.points
    
    recent_solves = UserChallenge.query.filter_by(user_id=current_user.id, solved=True)\
        .order_by(UserChallenge.solved_at.desc()).limit(5).all()
    
    recent_challenges = []
    for solve in recent_solves:
        challenge = Challenge.query.get(solve.challenge_id)
        if challenge:
            recent_challenges.append(challenge)
    
    categories = {}
    for cat in ['SQLI', 'CRYPTO', 'STEGO', 'CODE', 'RECON', 'LOGIC', 'MIXED']:
        total = Challenge.query.filter_by(category=cat).count()
        solved_cat = db.session.query(UserChallenge).join(Challenge)\
            .filter(UserChallenge.user_id == current_user.id, 
                   UserChallenge.solved == True,
                   Challenge.category == cat).count()
        categories[cat] = {'total': total, 'solved': solved_cat}
    
    horcruxes = [
        {'name': 'Tom Riddle\'s Diary', 'points': 100, 'unlocked': True},
        {'name': 'Marvolo Gaunt\'s Ring', 'points': 112, 'unlocked': True},
        {'name': 'Slytherin\'s Locket', 'points': 111, 'unlocked': True},
        {'name': 'Hufflepuff\'s Cup', 'points': 110, 'unlocked': True},
        {'name': 'Ravenclaw\'s Diadem', 'points': 110, 'unlocked': total_points >= 650},
        {'name': 'Nagini', 'points': 108, 'unlocked': total_points >= 900},
        {'name': 'Harry Potter', 'points': 108, 'unlocked': total_points >= 1200},
    ]
    
    return render_template('dashboard.html',
                          solved=solved,
                          total_points=total_points,
                          recent_challenges=recent_challenges,
                          categories=categories,
                          horcruxes=horcruxes)

@app.route('/challenges')
@login_required
def challenges():
    challenges = Challenge.query.filter_by(visible=True).order_by(Challenge.order_num).all()
    solved_ids = [uc.challenge_id for uc in UserChallenge.query.filter_by(
        user_id=current_user.id, solved=True).all()]
    return render_template('challenges.html', challenges=challenges, solved_ids=solved_ids)

@app.route('/challenge/<int:challenge_id>', methods=['GET', 'POST'])
@login_required
def challenge_detail(challenge_id):
    challenge = Challenge.query.get_or_404(challenge_id)
    solved = UserChallenge.query.filter_by(
        user_id=current_user.id, 
        challenge_id=challenge_id,
        solved=True
    ).first() is not None
    
    purchased_hints = [h.hint_level for h in HintPurchase.query.filter_by(
        user_id=current_user.id, 
        challenge_id=challenge_id
    ).all()]
    
    # Capture search results if they exist (for SQL injection challenges)
    search_results = None
    search_query = None
    search_error = None
    
    if 'spell' in request.args and challenge.file_path and 'search.php' in str(challenge.file_path):
        spell = request.args.get('spell', '')
        import sqlite3
        conn = sqlite3.connect('instance/horcrux.db')
        cursor = conn.cursor()
        try:
            search_query = f"SELECT id, spell_name, incantation, description, discovered_by FROM spells WHERE incantation LIKE '%{spell}%' OR spell_name LIKE '%{spell}%'"
            cursor.execute(search_query)
            search_results = cursor.fetchall()
            conn.close()
        except Exception as e:
            search_error = str(e)
            conn.close()
    
    # Capture login bypass results
    login_result = None
    login_granted = None
    login_flag = None
    login_error = None
    
    if request.method == 'POST' and challenge.file_path and 'login_bypass' in str(challenge.file_path):
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        
        import sqlite3
        conn = sqlite3.connect('instance/horcrux.db')
        cursor = conn.cursor()
        try:
            login_query = f"SELECT * FROM diary_users WHERE username = '{username}' AND password = '{password}' LIMIT 1"
            cursor.execute(login_query)
            user = cursor.fetchone()
            conn.close()
            
            if user:
                login_granted = True
                login_flag = 'FLAG{d14ry_10g1n_byp4ss_102}'
                login_result = True
            else:
                login_granted = False
                login_error = 'Invalid credentials'
                login_result = True
        except Exception as e:
            login_error = str(e)
            login_result = True
            conn.close()
    
    return render_template('challenge_detail.html',
                          challenge=challenge,
                          solved=solved,
                          purchased_hints=purchased_hints,
                          user_tokens=current_user.tokens,
                          search_results=search_results,
                          search_query=search_query,
                          search_error=search_error,
                          login_result=login_result,
                          login_granted=login_granted,
                          login_flag=login_flag,
                          login_error=login_error)

@app.route('/submit_flag/<int:challenge_id>', methods=['POST'])
@login_required
def submit_flag(challenge_id):
    challenge = Challenge.query.get_or_404(challenge_id)
    submitted_flag = request.form.get('flag', '').strip()
    
    existing = UserChallenge.query.filter_by(
        user_id=current_user.id,
        challenge_id=challenge_id,
        solved=True
    ).first()
    
    if existing:
        flash('You already captured this Horcrux fragment!', 'info')
        return redirect(url_for('challenge_detail', challenge_id=challenge_id))
    
    attempt = UserChallenge.query.filter_by(
        user_id=current_user.id,
        challenge_id=challenge_id
    ).first()
    
    if not attempt:
        attempt = UserChallenge(
            user_id=current_user.id,
            challenge_id=challenge_id,
            attempts=1
        )
        db.session.add(attempt)
    else:
        attempt.attempts += 1
    
    if submitted_flag == challenge.flag:
        attempt.solved = True
        attempt.solved_at = datetime.utcnow()
        current_user.points += challenge.points
        challenge.solves += 1
        db.session.commit()
        flash(f'🏆 You\'ve Captured the FLAG! +{challenge.points} points!', 'success')
    else:
        db.session.commit()
        flash(f'❌ Wrong flag. Ibrahim I. FWSD-B2025! laughs at your attempt.', 'danger')
    
    return redirect(url_for('challenge_detail', challenge_id=challenge_id))
@app.route('/buy_hint/<int:challenge_id>/<int:hint_level>', methods=['POST'])
@login_required
def buy_hint(challenge_id, hint_level):
    challenge = Challenge.query.get_or_404(challenge_id)
    
    existing = HintPurchase.query.filter_by(
        user_id=current_user.id,
        challenge_id=challenge_id,
        hint_level=hint_level
    ).first()
    
    if existing:
        flash('You already purchased this hint!', 'info')
        return redirect(url_for('challenge_detail', challenge_id=challenge_id))
    
    if hint_level == 1:
        cost = challenge.hint1_cost
    elif hint_level == 2:
        cost = challenge.hint2_cost
    elif hint_level == 3:
        cost = challenge.hint3_cost
    else:
        flash('Invalid hint level!', 'danger')
        return redirect(url_for('challenge_detail', challenge_id=challenge_id))
    
    if current_user.tokens < cost:
        flash('Not enough tokens!', 'danger')
        return redirect(url_for('challenge_detail', challenge_id=challenge_id))
    
    purchase = HintPurchase(
        user_id=current_user.id,
        challenge_id=challenge_id,
        hint_level=hint_level
    )
    current_user.tokens -= cost
    db.session.add(purchase)
    db.session.commit()
    
    flash(f'Hint {hint_level} unlocked!', 'success')
    return redirect(url_for('challenge_detail', challenge_id=challenge_id))

@app.route('/leaderboard')
@app.route('/leaderboard')
@login_required  # Add this line to require login
def leaderboard():
    # Get top users by points (only users with points > 0)
    top_users = User.query.filter(User.points > 0).order_by(User.points.desc()).limit(50).all()
    
    # Calculate house standings (only from users with points > 0)
    houses = {
        'Ravenclaw': 0,
        'Gryffindor': 0,
        'Hufflepuff': 0,
        'Slytherin': 0
    }
    
    house_counts = {
        'Ravenclaw': 0,
        'Gryffindor': 0,
        'Hufflepuff': 0,
        'Slytherin': 0
    }
    
    for user in User.query.filter(User.points > 0).all():
        house = user.house
        if house in houses:
            houses[house] += user.points
            house_counts[house] += 1
    
    # Find leading house
    max_points = max(houses.values()) if houses.values() else 0
    
    # Combine data for template
    house_data = {}
    for house in houses:
        house_data[house] = houses[house]
        house_data[f'{house}_count'] = house_counts[house]
    
    return render_template('leaderboard.html',
                          users=top_users,
                          houses=house_data,
                          max_house=max_points,
                          current_user=current_user)

# ==================== CHALLENGE ENDPOINTS ====================
@app.route('/challenges/diary/search')
def diary_search():
    spell = request.args.get('spell', '')
    import sqlite3
    conn = sqlite3.connect('instance/horcrux.db')
    cursor = conn.cursor()
    try:
        query = f"SELECT id, spell_name, incantation, description, discovered_by FROM spells WHERE incantation LIKE '%{spell}%' OR spell_name LIKE '%{spell}%'"
        cursor.execute(query)
        results = cursor.fetchall()
        conn.close()
        return render_template('spell_search.html', spell=spell, results=results, query=query)
    except Exception as e:
        conn.close()
        return render_template('spell_search.html', spell=spell, error=str(e), query=query)

@app.route('/challenges/diary/login_bypass', methods=['GET', 'POST'])
def diary_login_bypass():
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        
        import sqlite3
        conn = sqlite3.connect('instance/horcrux.db')
        cursor = conn.cursor()
        try:
            query = f"SELECT * FROM diary_users WHERE username = '{username}' AND password = '{password}' LIMIT 1"
            cursor.execute(query)
            user = cursor.fetchone()
            conn.close()
            
            if user:
                return render_template('diary_access.html',
                                     granted=True,
                                     flag='FLAG{d14ry_10g1n_byp4ss_102}',
                                     query=query)
            else:
                return render_template('diary_access.html',
                                     granted=False,
                                     error='Invalid credentials',
                                     query=query)
        except Exception as e:
            conn.close()
            return render_template('diary_access.html',
                                 error=str(e),
                                 query=query)
    
    return render_template('diary_login.html')

@app.route('/robots.txt')
def robots_txt():
    return "User-agent: *\nDisallow: /secret/\n# FLAG{r0b0ts_ftw_001}"

@app.route('/secret/backup.zip')
def backup_file():
    return "This is a backup file. FLAG{b4ckup_f1l3s_4r3_g0ld}"

@app.route('/admin')
@login_required
@admin_required
def admin_panel():
    challenges = Challenge.query.all()
    users = User.query.all()
    return render_template('admin.html', challenges=challenges, users=users)

@app.route('/admin/add_challenge', methods=['POST'])
@login_required
@admin_required
def add_challenge():
    challenge = Challenge(
        title=request.form.get('title'),
        category=request.form.get('category'),
        difficulty=request.form.get('difficulty'),
        description=request.form.get('description'),
        points=int(request.form.get('points')),
        flag=request.form.get('flag'),
        hint1=request.form.get('hint1'),
        hint2=request.form.get('hint2'),
        hint3=request.form.get('hint3'),
        order_num=int(request.form.get('order_num', 0))
    )
    db.session.add(challenge)
    db.session.commit()
    flash('Challenge added successfully!', 'success')
    return redirect(url_for('admin_panel'))

# ==================== ERROR HANDLERS ====================
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(e):
    db.session.rollback()
    return render_template('500.html'), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=5000, debug=True)