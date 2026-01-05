import pyxel # pyxelモジュールのインポート
import json

coins = []  # コインを保存するリスト


# シーン定義
SCENE_TITLE = 0
SCENE_SAVE = 1
SCENE_COMBAT = 2
SCENE_GAMEOVER = 3 
SCENE_GAMECLEAR = 4
SCENE_RULES = 5


# Moneyのクラス定義
class Money:
    speed = 3 # Moneyの移動速度

    # Moneyクラスの初期化
    def __init__(self):
        self.x = pyxel.rndi(80, 120) # x座標をランダムに初期化
        self.y = pyxel.rndi(-160, -10) # y座標をランダムに初期化
        self.type = pyxel.rndi(1, 4)  # self.typeを1,2,3,4のいずれかで初期化する

    # Moneyクラスの移動メソッド
    def update(self):
        self.y += Money.speed  # インスタンス自身を移動させる
        if self.y >= 210:
            # 画面下に到達したらリスポーン
            self.x = pyxel.rndi(80, 120)
            self.y = pyxel.rndi(-160, -10) 
            self.type = pyxel.rndi(1, 4) # typeも再設定

    # Moneyクラスの描画メソッド
    def draw(self):
        if self.type == 1:
            pyxel.blt(self.x - 8, self.y - 8, 1, 0, 0, 16, 16, 6)

        elif self.type == 2:
            pyxel.blt(self.x - 8, self.y - 8, 1, 16, 0, 16, 16, 6)

        elif self.type == 3:
            pyxel.blt(self.x - 8, self.y - 8, 1, 32, 0, 16, 16, 6)

        elif self.type == 4:
            pyxel.blt(self.x - 8, self.y - 8, 1, 48, 0, 16, 16, 6)


# GhostSAVEのクラス定義
class GhostSAVE:
    def __init__(self):
        self.x = 0# GhostSAVEの初期化

    def move(self):
        self.x = pyxel.mouse_x # GhostSAVEの移動メソッド

    def draw(self):
        pyxel.blt(self.x - 8, 180 - 8, 0, 0, 0, 16, 16, 6) # GhostSAVEの描画メソッド

    def catch(self, money): # Moneyとの当たり判定メソッド
        if money.y >= 207:# y座標が207以上の場合
            if self.x - 8 < money.x < self.x + 8: # x座標がGhostSAVEの幅内にある場合
                return True # 当たった場合はTrueを返す
        else:
            return False # 当たらなかった場合はFalseを返す


# GhostCOMBATのクラス定義
class GhostCOMBAT:
    def __init__(self): # GhostCOMBATの初期化
        self.x = 0
        self.y = 180

    def update(self): # GhostCOMBATの移動メソッド
        self.x = pyxel.mouse_x # GhostCOMBATのx座標をマウスのx座標に設定
        self.y = 180 # GhostCOMBATのy座標を固定に設定

    def draw(self): # GhostCOMBATの描画メソッド
        pyxel.blt(self.x, self.y, 0, 0, 0, 16, 16, 6)


# Bossのクラス定義
class Boss:
    speed = 0.8 # Bossの移動速度

    def __init__(self):
        self.x = 92
        self.y = 20
        self.hp = 0
        self.alive = True  # 生存の状態

    def update(self, coin):
        #自動で画面内をランダムに加速せずゆっくり左右に移動する
        self.x += Boss.speed
        if self.x <= 0 or self.x >= 184:
            Boss.speed = -Boss.speed  # 方向転換
        if (
            self.alive # Bossのhpが5000未満の場合のみ当たり判定を行う
            and self.x <= coin.x <= self.x + 16 # 弾丸が敵の範囲内にあるか
            and self.y <= coin.y <= self.y + 16 # 弾丸が敵の範囲内にあるか
        ):
            coins.remove(coin)  # 敵に当たったらその弾丸をリストから削除
            self.hp += 100 # 敵のHPを減らす
            if self.hp >= 3000:# 敵のHPが3000以上になったら
                self.alive = False # 敵を倒す

    def draw(self):
        if self.alive: # 敵が生きている場合のみ描画
            pyxel.blt(self.x, self.y, 2, 0, 0, 32, 32, 6)

# Coinのクラスの定義
class Coin:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        coins.append(self) # コインをリストに追加

    def update(self):
        self.x += 0  # 水平方向には動かない
        self.y -= 20   # 常に上に動き続ける
        if pyxel.btnp(pyxel.KEY_SPACE): # スペースキーが押されたら
            self.y -= 16  # スペースキーを押したらさらに上に動く

        if self.y < -16:
            coins.remove(self)  # 画面外に出たらリストから削除

    # コインの描画
    def draw(self):
        pyxel.blt(self.x - 8, self.y, 1, 0, 0, 16, 16, 0)


# Appのクラス定義
class App:
    def __init__(self):
        pyxel.init(200, 200, title="Earn money,Ghost!")
        pyxel.load("my_resource.pyxres")
        self.reset()
        self.scene = SCENE_TITLE
        self.ghostcombat = GhostCOMBAT()
        self.boss = Boss()
        # ファイル（music.json）からサウンドのデータを読み込む
        with open(f"./music.json", "rt") as fin:
            self.music = json.loads(fin.read())

        # 読み込んだデータをサウンドの0,1,2,3に設定する
        for i, sound in enumerate(self.music):
            pyxel.sounds[i].set(*sound)

        # 0から3に登録したものを1つのミュージック（0番）にまとめる
        pyxel.musics[0].set([0], [1], [2], [3])

        # 0番のミュージックをループ再生する
        pyxel.playm(0, loop=True)

        pyxel.run(self.update, self.draw)

    def reset(self):
        # 複数の Money を生成して時間差で出現させる
        # 初期Yは Money.__init__ でランダム設定されるので、そのまま複数作成する
        self.moneys = [Money() for _ in range(5)]
        self.ghostsave = GhostSAVE()
        self.ghostcombat = GhostCOMBAT()
        self.boss = Boss()
        self.score = 0
        self.time = 30
        self.ammo = 0

    def update(self):
        if self.scene == SCENE_TITLE:
            self.update_title_scene()
        elif self.scene == SCENE_RULES:
            self.update_rules_scene()
        elif self.scene == SCENE_SAVE:
            self.update_save_scene()
        elif self.scene == SCENE_GAMEOVER:
            self.update_gameover_scene()
        elif self.scene == SCENE_GAMECLEAR:
            self.update_gameclear_scene()
        elif self.scene == SCENE_COMBAT:
            self.update_combat_scene()

    # タイトル画面の処理
    def update_title_scene(self):
        if pyxel.btnp(pyxel.KEY_RETURN):
            self.scene = SCENE_SAVE
        if pyxel.btnp(pyxel.KEY_R):
            self.scene = SCENE_RULES

    # ルール画面の処理
    def update_rules_scene(self):
        if pyxel.btnp(pyxel.KEY_R):
            self.scene = SCENE_TITLE

    # 貯蓄画面の処理
    def update_save_scene(self):
        # すべての Money を移動・当たり判定する
        for m in self.moneys:
            m.update()
            if self.ghostsave.catch(m):
                # タイプごとにスコアを変える
                if m.type == 1:
                    pyxel.sound(0).set(
                        "c3e3g3",  # Notes (音階)
                        "s",  # Tones (音色)
                        "457",  # Volumes (音量)
                        "nnf",  # Effects (エフェクト)
                        3,  # Speed (速度),
                    )
                    pyxel.play(0, 0)  # コイン取得音を再生
                    self.score += 3000
                elif m.type == 2:
                    pyxel.sound(1).set("f2c2", "s", "64", "s", 4)
                    pyxel.play(0, 1)
                    self.score -= 1000
                elif m.type == 3:
                    pyxel.sound(1).set("f2c2", "s", "64", "s", 4)
                    pyxel.play(0, 1)
                    self.score -= 2000
                elif m.type == 4:
                    pyxel.sound(1).set("f2c2", "s", "64", "s", 4)
                    pyxel.play(0, 1)
                    self.score -= 2000
                m.x = pyxel.rndi(50, 150)
                m.y = pyxel.rndi(-160, -10)
                m.type = pyxel.rndi(1, 4)

        if pyxel.frame_count % 30 == 0:
            self.time -= 1
        if self.time <= 0:
            # ★変更: 稼いだスコアをそのまま「残弾数」にする
            # マイナスの場合は0発にする
            self.ammo = max(0, self.score)
            self.scene = SCENE_COMBAT
        self.ghostsave.move()

    # 戦闘画面の処理
    def update_combat_scene(self):
        # スペースキーが押され、かつ残弾(ammo)があるなら発射
        if pyxel.btn(pyxel.KEY_SPACE) and self.ammo > 0:
            # 連射速度を調整（4フレームに1回発射）
            if pyxel.frame_count % 4 == 0:
                # GhostCOMBATの位置からコインを発射
                Coin(self.ghostcombat.x, self.ghostcombat.y)
                self.ammo -= 100  # 残弾を1つ減らす

        # ★修正: リストを操作するため、コピー[:]を使ってループする（バグ回避）
        for coin in coins[:]: # すべての Coin を移動・当たり判定する
            coin.update() # Coinの移動
            self.boss.update(coin) # Bossへの当たり判定
        self.ghostcombat.update() 

        # ボスが倒されたらゲームクリアシーンへ
        if not self.boss.alive:
            self.scene = SCENE_GAMECLEAR
        # 残弾が0で、かつ画面上にコインが存在しない場合はゲームオーバーシーンへ
        if self.ammo <= 0 and len(coins) == 0:
            self.scene = SCENE_GAMEOVER

    # ゲームオーバー画面の処理
    def update_gameover_scene(self):
        # もしRキーが押されたら:
        if pyxel.btnp(pyxel.KEY_R):
            # resetメソッドを呼び出して、ゲームの状態を初期化をする
            self.reset()
            # シーンをプレイ画面に変更する
            self.scene = SCENE_SAVE

    # ゲームクリア画面の処理
    def update_gameclear_scene(self):
        # もしEキーが押されたら:
        if pyxel.btnp(pyxel.KEY_RETURN):
            # resetメソッドを呼び出して、ゲームの状態を初期化をする
            self.reset()
            # シーンを初期画面に変更する
            self.scene = SCENE_TITLE

    # 描画処理の振り分け
    def draw(self):
        if self.scene == SCENE_TITLE:
            self.draw_title_scene()
        elif self.scene == SCENE_RULES:
            self.draw_rules_scene()
        elif self.scene == SCENE_SAVE:
            self.draw_save_scene()
        elif self.scene == SCENE_COMBAT:
            self.draw_combat_scene()
        elif self.scene == SCENE_GAMEOVER:
            self.draw_gameover_scene()
        elif self.scene == SCENE_GAMECLEAR:
            self.draw_gameclear_scene()

    # タイトル画面の描画
    def draw_title_scene(self):
        pyxel.cls(6)
        pyxel.text(65, 56, "Earn money,Ghost!", 0)
        pyxel.blt(92, 80, 0, 0, 0, 16, 16, 6) #描画するxy座標、画像番号、画像のx,y座標、幅、高さ、透明色
        pyxel.blt(75, 80, 0, 48, 0, 16, 16, 6)
        pyxel.blt(110, 80, 0, 0, 16, 16, 16, 6)
        pyxel.blt(60, 80, 0, 16, 16, 16, 16, 6)
        pyxel.blt(125, 80, 0, 32, 16, 16, 16, 6)
        pyxel.text(71, 140, "- PRESS ENTER -", 0)
        pyxel.text(60, 160, "- PRESS R FOR RULES -", 0)

    # ルール画面の描画
    def draw_rules_scene(self):
        pyxel.cls(6)
        pyxel.text(20, 50, "RULES", 0)
        pyxel.text(10, 65, "1. Catch the money with GhostSAVE", 0)
        pyxel.blt(10, 75, 1, 0, 0, 16, 16, 6)
        pyxel.text(17, 80, "   - Coin: +3000 yen", 0)
        pyxel.blt(10, 91, 1, 16, 0, 16, 16, 6)
        pyxel.text(17, 96, "   - Karaoke: -1000 yen", 0)
        pyxel.blt(10, 107, 1, 32, 0, 16, 16, 6)
        pyxel.text(17, 112, "   - Clothes: -2000 yen", 0)
        pyxel.blt(10, 119, 1, 48, 0, 16, 16, 6)
        pyxel.text(17, 126, "   - Food: -2000 yen", 0)
        pyxel.text(10, 140, "2. Use the earned money as saving in streaming", 0)
        # 推しにチップを送ると書く
        pyxel.text(10, 150, "3. Send tips to Ibrahim", 0)
        pyxel.text(50, 180, "- PRESS R TO RETURN -", 0)

    # 貯蓄画面の描画
    def draw_save_scene(self):
        pyxel.cls(6)
        pyxel.blt(175, 100, 0, 16, 0, 16, 16, 6)
        pyxel.blt(15, 100, 0, 32, 0, 16, 16, 6)
        pyxel.blt(175, 130, 0, 16, 16, 16, 16, 6)
        pyxel.blt(15, 130, 0, 0, 16, 16, 16, 6)
        pyxel.blt(175, 70, 0, 48, 0, 16, 16, 6)
        pyxel.blt(15, 70, 0, 32, 16, 16, 16, 6)
        pyxel.rect(40, 0, 120, 200, 12)  # 縦長の長方形を描画
        # 全ての Money を描画
        for m in self.moneys:
            m.draw()

        pyxel.text(5, 5, "TOTAL:" + str(self.score) + "yen", 0)
        # 時間を表示
        pyxel.text(164, 5, "TIME:{:0>3}".format(self.time), 0) # 3桁表示
        # 真ん中に表示
        pyxel.text(75, 190, "Earn money!!", 8)
        self.ghostsave.draw()

    # 戦闘画面の描画
    def draw_combat_scene(self):
        pyxel.cls(6)
        for coin in coins:
            coin.draw()
        self.ghostcombat.draw()
        self.boss.draw()
        pyxel.text(5, 5, "TIP:" + str(self.boss.hp), 0)# HPを表示
        pyxel.text(5, 12, "SAVEING:" + str(self.ammo), 0)
        # 真ん中に「spaceでCoinを投げろ！」と表示
        pyxel.text(50, 190, "Send money by pressing SPACE!", 8)

    # ゲームオーバー画面の描画
    def draw_gameover_scene(self):
        pyxel.cls(0)
        pyxel.text(82, 83, "GAME OVER", 8)
        pyxel.text(65, 93, "You ran out of saving!", 6)
        # 投げたtipsを表示
        pyxel.text(70, 103, "Tips sent:" + str(self.boss.hp) + "yen", 6)
        pyxel.text(60, 140, "- PRESS R TO RESTART -", 6)

    def draw_gameclear_scene(self):
        pyxel.cls(0)
        # 文字は黄色
        pyxel.text(75, 83, "GAME CLEAR!", 10)
        pyxel.text(50, 100, "You've sent a lot of tips!", 6)
        # 残高を表示
        pyxel.text(50, 110, "Remaining saving:" + str(self.ammo) + "yen", 6)
        pyxel.text(65, 120, "- PRESS ENTER -", 6)


App()
