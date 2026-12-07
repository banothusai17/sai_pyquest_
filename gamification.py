def update_xp(user, points):

    user.xp += points

    user.level = (user.xp // 100) + 1

    if user.xp >= 1000:
        user.badge = "Python Master"
    elif user.xp >= 500:
        user.badge = "Code Warrior"
    elif user.xp >= 200:
        user.badge = "Python Explorer"
    else:
        user.badge = "Beginner"

    return user