Neon Sign Lite 1.0.0 - KATSU UE Tools
Copyright KATSU 2026 All Rights Reserved.

文字を打つと、光るネオン看板になります。無料です。
Unreal Engine 5.3 - 5.8、Windows（Win64）、C++ ソースのプラグイン。エンジンのプラグイン Procedural Mesh Component を使います（自動で有効になります）。

はじめかた
1. 編集 > プラグイン で「Neon Sign Lite」を有効にして、エディターを再起動します。
2. アクタを配置 で「Neon Sign」を探してレベルに置きます。看板は +X が正面です。壁の前に置きます。
3. Text（Shift+Enter で改行）・Font・Color・Pattern を選びます。どれも詳細パネルの一番上にあります。

文字
- 字体：Sans・Retro・Script（1語の文字がつながって1本の管になる）・Bold Outline（太い字のふちをなぞる）。
- 文字の高さ・字間・行間・そろえ方・角の丸み（Lettering）、管の太さ・まわりのガラス管（Tube）。

点き方（Pattern）
- Steady：点きっぱなし。
- Flicker On：点けたときに少しチカチカしてから、点きっぱなしになります。
- Blink：点滅（Speed＝1秒の点滅の回数、Blink On Part）。
- Broken Letter：1文字だけ壊れてチカチカ、ほかは点いたまま（Broken Letter＝何文字目か、-1 は Seed で決める）。
- Type On：1文字ずつ点きます（Speed＝1秒の文字数、Loop・Hold Time）。
- ボタン Replay Turn On で点くところをもう一度。Turn On At Start でゲーム開始時にも点くところを見せます。

光
- Cast Light：看板の前に光を置き、まわりの壁を看板の色で照らします（点き方に合わせて明るさが変わります）。

Blueprint
- Turn On・Turn Off・Toggle・Set Text・Set Color・Set Pattern・Replay Turn On・Get Lit Amount。
- 合図 On Turned On・On Turned Off。

Sequencer と Movie Render Queue
- On・Color・Brightness・Speed・Light Intensity にキーを打てます（看板をレベルシーケンスに追加）。
- On をキーで点けると点くところが再生されます。書き出しで毎回同じ絵にしたいときは Time Source を Manual にして Manual Time にキーを打ちます。

注意
- 使える文字：半角の英数字と記号。ほかの文字は飛ばします。
- 管の形は設定から作り、レベルのファイルには保存しません（レベルが小さく、保存が速い）。

完全版：Neon Tube FX
- 字体 34 種と自分の TTF／OTF の字体（日本語も）、スプラインに沿ったネオン、形 13 種、
  支えの金具・電源ケーブル・アクリル板、点き方 17 種と看板をまとめて動かす司令塔。

説明書（PDF）：https://drive.google.com/file/d/18j3mEGRek9PW71tjoH-V2Bej8lX5PDNX/view
サポート：katsu.ue.tools@gmail.com
字体のライセンス：Docs/ThirdPartyNotices.txt
