"""
Solar system + moons – texts stick to the moving bodies + meteor with gravity
Author : (Behnam Dorry)
Run outside Jupyter or use %matplotlib qt
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation

# ----------------  تنظیمات کلی  -----------------
plt.rcParams['figure.facecolor'] = 'black'
fig, ax = plt.subplots(figsize=(8, 8), facecolor='black')
ax.set_aspect('equal')
ax.set_xlim(-12, 12)
ax.set_ylim(-12, 12)
ax.axis('off')
ax.set_title('Solar System with Moons – Sticky Labels + Meteor', color='white', fontsize=14)

# ------------------  خورشید  --------------------
sun = plt.Circle((0, 0), 0.6, color='yellow', zorder=5)
ax.add_patch(sun)
sun_label = ax.text(0, -1.3, 'Sun', color='yellow', ha='center', va='top', fontsize=9)

# ------------  دادهٔ سیارات و قمرها  ------------
system = [
    {'r': 2.5, 'size': 0.20, 'color': 'deepskyblue', 'speed': 0.04, 'name': 'Earth', 'mass': 10,
     'moons': [{'r_m': 0.5, 'size_m': 0.06, 'color_m': 'lightgray', 'speed_m': 0.12, 'name_m': 'Moon', 'mass_m': 1}]},
    {'r': 4.0, 'size': 0.16, 'color': 'tomato', 'speed': 0.025, 'name': 'Mars', 'mass': 8,
     'moons': [{'r_m': 0.35, 'size_m': 0.04, 'color_m': 'darkgray', 'speed_m': 0.15, 'name_m': 'Phobos', 'mass_m': 0.5},
               {'r_m': 0.55, 'size_m': 0.045, 'color_m': 'silver', 'speed_m': 0.10, 'name_m': 'Deimos', 'mass_m': 0.5}]},
    {'r': 6.5, 'size': 0.45, 'color': 'orange', 'speed': 0.015, 'name': 'Jupiter', 'mass': 50,
     'moons': [{'r_m': 0.7, 'size_m': 0.07, 'color_m': 'khaki', 'speed_m': 0.18, 'name_m': 'Io', 'mass_m': 2},
               {'r_m': 0.9, 'size_m': 0.08, 'color_m': 'tan', 'speed_m': 0.13, 'name_m': 'Europa', 'mass_m': 2}]},
    {'r': 9.0, 'size': 0.35, 'color': 'goldenrod', 'speed': 0.01, 'name': 'Saturn', 'mass': 40,
     'moons': [{'r_m': 0.8, 'size_m': 0.08, 'color_m': 'wheat', 'speed_m': 0.14, 'name_m': 'Titan', 'mass_m': 2}]},
]

# جرم خورشید (بسیار بزرگ)
sun_mass = 100

# --------------  مدارهای سفید سیارات  --------------
for p in system:
    th = np.linspace(0, 2*np.pi, 300)
    ax.plot(p['r']*np.cos(th), p['r']*np.sin(th), color='white', lw=0.8, alpha=0.4)

# --------------  ساخت Patch و Label ها  --------------
planet_patches, planet_labels = [], []
moon_patches, moon_labels = [], []

for p in system:
    # سیاره
    pc = plt.Circle((p['r'], 0), p['size'], color=p['color'], zorder=10)
    ax.add_patch(pc)
    planet_patches.append(pc)
    pl = ax.text(p['r'], -p['size']-0.4, p['name'], color=p['color'],
                 ha='center', va='top', fontsize=8, zorder=11)
    planet_labels.append(pl)

    # قمرها
    ml, mlab = [], []
    for m in p['moons']:
        mc = plt.Circle((p['r']+m['r_m'], 0), m['size_m'], color=m['color_m'], zorder=9)
        ax.add_patch(mc)
        ml.append(mc)
        mt = ax.text(p['r']+m['r_m'], -m['size_m']-0.25, m['name_m'],
                     color=m['color_m'], ha='center', va='top', fontsize=7, zorder=11)
        mlab.append(mt)
    moon_patches.append(ml)
    moon_labels.append(mlab)

# ----------------  شهاب سنگ  ----------------
meteor = None
meteor_trail = []
meteor_active = False
meteor_pos = None
meteor_vel = None
meteor_size = 0.05
G = 0.1  # ثابت گرانشی

def create_meteor(x, y):
    """ایجاد یک شهاب سنگ جدید در موقعیت کلیک"""
    global meteor, meteor_trail, meteor_active, meteor_pos, meteor_vel
    meteor_pos = np.array([x, y], dtype=float)
    
    # محاسبه جهت به سمت خورشید
    direction_to_sun = -meteor_pos / np.linalg.norm(meteor_pos)
    
    # سرعت اولیه به سمت خورشید با کمی انحراف تصادفی
    initial_speed = 0.3
    random_angle = np.random.uniform(-0.2, 0.2)  # انحراف تصادفی کوچک
    cos_a, sin_a = np.cos(random_angle), np.sin(random_angle)
    rotated_direction = np.array([
        direction_to_sun[0] * cos_a - direction_to_sun[1] * sin_a,
        direction_to_sun[0] * sin_a + direction_to_sun[1] * cos_a
    ])
    
    meteor_vel = rotated_direction * initial_speed
    meteor = plt.Circle((x, y), meteor_size, color='white', zorder=15)
    ax.add_patch(meteor)
    meteor_trail = []
    meteor_active = True

def update_meteor():
    """به روزرسانی موقعیت شهاب سنگ با درنظرگیری جاذبه"""
    global meteor_pos, meteor_vel, meteor_active, meteor
    
    if not meteor_active:
        return None
    
    # محاسبه نیروی گرانش از خورشید
    r_to_sun = -meteor_pos
    distance_to_sun = np.linalg.norm(r_to_sun)
    force_sun = (G * sun_mass / (distance_to_sun**2 + 0.1)) * r_to_sun / distance_to_sun
    
    # محاسبه نیروی گرانش از سیارات و قمرها
    total_force = force_sun
    
    for j, p in enumerate(system):
        # موقعیت سیاره
        ang_p = current_frame * p['speed']
        x_p, y_p = p['r']*np.cos(ang_p), p['r']*np.sin(ang_p)
        planet_pos = np.array([x_p, y_p])
        
        # فاصله تا سیاره
        r_to_planet = planet_pos - meteor_pos
        distance_to_planet = np.linalg.norm(r_to_planet)
        
        # اگر خیلی نزدیک شد، جذب شود
        if distance_to_planet < p['size'] * 2:
            meteor_active = False
            return meteor
        
        # نیروی گرانش سیاره
        if distance_to_planet > 0.1:
            force_planet = (G * p['mass'] / (distance_to_planet**2 + 0.1)) * r_to_planet / distance_to_planet
            total_force += force_planet
        
        # نیروی گرانش قمرها
        for k, m in enumerate(p['moons']):
            ang_m = current_frame * m['speed_m']
            x_m = x_p + m['r_m']*np.cos(ang_m)
            y_m = y_p + m['r_m']*np.sin(ang_m)
            moon_pos = np.array([x_m, y_m])
            
            r_to_moon = moon_pos - meteor_pos
            distance_to_moon = np.linalg.norm(r_to_moon)
            
            # اگر خیلی نزدیک شد، جذب شود
            if distance_to_moon < m['size_m'] * 2:
                meteor_active = False
                return meteor
            
            # نیروی گرانش قمر
            if distance_to_moon > 0.1:
                force_moon = (G * m['mass_m'] / (distance_to_moon**2 + 0.1)) * r_to_moon / distance_to_moon
                total_force += force_moon
    
    # به روزرسانی سرعت و موقعیت
    meteor_vel += total_force * 0.1
    meteor_pos += meteor_vel
    
    # اضافه کردن به دنباله (trail)
    meteor_trail.append(meteor_pos.copy())
    if len(meteor_trail) > 20:  # محدودیت طول دنباله
        meteor_trail.pop(0)
    
    # بررسی برخورد با خورشید
    if distance_to_sun < 0.8:
        meteor_active = False
        return meteor
    
    # به روزرسانی موقعیت گرافیکی
    meteor.center = meteor_pos
    
    return meteor

def on_click(event):
    """هندلر کلیک موس"""
    if event.inaxes == ax:
        create_meteor(event.xdata, event.ydata)

# اتصال هندلر کلیک
fig.canvas.mpl_connect('button_press_event', on_click)

# ------------------  تابع انیمیشن  ------------------
current_frame = 0

def animate(frame):
    global current_frame
    current_frame = frame
    
    artists = [sun, sun_label]
    
    for j, p in enumerate(system):
        # موقعیت سیاره
        ang_p = frame * p['speed']
        x_p, y_p = p['r']*np.cos(ang_p), p['r']*np.sin(ang_p)
        planet_patches[j].center = (x_p, y_p)
        planet_labels[j].set_position((x_p, y_p - p['size'] - 0.4))
        artists += [planet_patches[j], planet_labels[j]]

        # موقعیت قمرها
        for k, m in enumerate(p['moons']):
            ang_m = frame * m['speed_m']
            x_m = x_p + m['r_m']*np.cos(ang_m)
            y_m = y_p + m['r_m']*np.sin(ang_m)
            moon_patches[j][k].center = (x_m, y_m)
            moon_labels[j][k].set_position((x_m, y_m - m['size_m'] - 0.25))
            artists += [moon_patches[j][k], moon_labels[j][k]]
    
    # به روزرسانی شهاب سنگ
    if meteor_active:
        meteor_artist = update_meteor()
        if meteor_artist:
            artists.append(meteor_artist)
            
            # رسم دنباله شهاب سنگ
            if len(meteor_trail) > 1:
                trail_x = [pos[0] for pos in meteor_trail]
                trail_y = [pos[1] for pos in meteor_trail]
                trail_line, = ax.plot(trail_x, trail_y, color='cyan', alpha=0.6, linewidth=1, zorder=14)
                artists.append(trail_line)
    
    return artists

# ------------------  اجرای انیمیشن  ------------------
ani = animation.FuncAnimation(fig, animate, frames=2000, interval=50, blit=True)
plt.show()