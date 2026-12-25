# センサー・ハードウェア 5/8: 手(ハンド・グリッパと触覚)

12/26(土) の分 / 読んだ論文 25 本

**今日のねらい**: 掴むための機構と、触って分かるためのセンサ

## 前回の続き

「センサー・ハードウェア」は今日から始まります。全 8 段階の予定です。

1. 関節とアクチュエータ
2. 体の状態を測る(力覚・トルク・IMU)
3. 脚とヒューマノイドの機構
4. カメラ(キャリブレーション・深度・ステレオ)
5. 手(ハンド・グリッパと触覚)
6. 測距センサ(LiDAR とレーダー)
7. ソフトロボットと低コスト・オープンなハード
8. 速く動くロボット(ドローンとイベントカメラ)

## 今日の3本

### [GelSight: High-Resolution Robot Tactile Sensors for Estimating Geometry and Force](https://www.semanticscholar.org/paper/209a2428749696b5e42a7cddde77494cf824e4fe)
2017, Italian National Conference on Sensors, 被引用 1659 / 重要度 ★★★★★

ソフトエラストマー表面の変形をカメラで撮像し、物体形状・接触力・スリップを高空間分解能で推定する視覚ベース触覚センサーGelSightを開発した。従来の接触力のみを測るセンサーと異なり、垂直・横方向の変形を直接計測して物体形状を復元する。ロボットハンドへの実装を含め、素材認識や把持中の位置推定など複数のタスクで有効性を示した。

**新しさ**: 従来の力センシング型触覚センサーに対して、変形の画像から幾何情報を高解像度で復元する方式を提案した点が新しい。

### [Soft robotics: Biological inspiration, state of the art, and future research](https://www.semanticscholar.org/paper/b29f6a3ae126dab739dd27160bf8d0248b77a071)
2008, 被引用 1560 / 重要度 ★★★★★

剛性の高い従来ロボットは非構造環境での操作が困難であるという問題に対し、生物(タコのアームやゾウの鼻など)の軟体構造に着想を得たソフトロボティクスの可能性を議論している。冗長な自由度を持つ軟体構造により、雑然とした環境でも繊細なタスクが可能になることを示し、設計・モデリング・製造・制御の現状と課題を整理した。

**新しさ**: 従来の剛性ロボット研究に対して、生物の軟体構造に着想を得たソフトロボティクスという新しいパラダイムを包括的にレビューした先駆的な論文。

### [Trends and challenges in robot manipulation](https://www.semanticscholar.org/paper/fee1e72a23203f00943db68ba9c0e444e12097aa)
2019, Science, 被引用 1127 / 重要度 ★★★★★

ロボットマニピュレーションの進展を1960年代から現在まで包括的にレビューした。単純なピンチグリッパから、ランダムに集まった物体を識別・選択・操作するシステムへの進化を整理している。コンピュータビジョン、処理能力、触覚センサーの進歩がマニピュレーションを駆動していることを示した。

**新しさ**: 従来のレビューが個別技術に焦点を当てていたのに対し、環境適応型マニピュレーションの全体像を視覚・触覚・AIの統合視点で整理した点が新しい。

## この段階の流れ

ソフトロボティクスの概念提起から器用な手への道

剛性の高い従来ロボットが雑然とした環境で物を掴むのに困難であるという課題に対し、2008年のソフトロボティクス論文がタコのアームやゾウの鼻などの生物に着想を得た軟体構造の可能性を提示した。続く2013年のレビューは弾性体で作られたソフトアクチュエータや電子皮膚・エネルギーハーベスタの研究を包括的に整理し、材料と駆動の基盤を固めた。一方、義手の制御では2014年に表面筋電図と把持力を対応付けたベンチマークデータベースが公開され、機械学習による手動作識別の実用性が示された。

触覚センサの面では、2015年のカメレオン型電子皮膚が圧力と色変化を双方向に統合し、2016年の超柔軟光電型電子皮膚が指でのパルスオキシメータ動作を実証した。転機は2017年のGelSightで、ソフトエラストマー表面の変形をカメラで撮像する視覚ベース触覚により物体形状・接触力・スリップを高空間分解能で推定できることを示した。同年の摩擦電ナノジェネレータ型電子皮膚は引張率1160%と可視光透過率96.2%を両立し自己発電も実現した。2018年には7種類以上の刺激を同時検出するマトリクスネットワーク型電子皮膚や、真皮構造を模した接線力識別可能な軟性電子皮膚が現れ、多モーダル化が進行した。

マニピュレーション全体のレビュー(2019年)はピンチグリッパからランダム物体の識別・選択・操作への進化を整理し、触覚センサーの重要性を指摘した。2020年のDIGITはビジョンベース触覚を小型化して多指ハンドに実装可能とし、インハンドマニピュレーションへの応用を示した。同年の全ナノファイバー型電子皮膚は通気性・生分解性も備えた。その後、2024年のUMIが人間デモをそのままロボットポリシーに移せる汎用インターフェースを提案し、2025年には大規模マニピュレーションプラットフォームAgiBot World Colosseoが100万超の軌跡でデータ規模を桁違いに広げた。器用な手や視触覚センサーへの拡張も示されている。高温動作する摩擦電触覚センサー、階層型VLAモデルHAMSTER、ニューロモフィック触覚を統合した生体模倣義手、エゴセントリック動画からのVLA事前学習など、2025年の論文群は触覚ハードウェアと大規模学習の融合が進んでいることを示す。今この分野は、個別の機構・センサ改良から、大規模データと器用な手を組み合わせたオープンワールド対応のマニピュレーションへ向かっている。

## 今日読んだ論文(年順)

- **2008** [Soft robotics: Biological inspiration, state of the art, and future research](https://www.semanticscholar.org/paper/b29f6a3ae126dab739dd27160bf8d0248b77a071) ★★★★★ — 剛性の高い従来ロボットは非構造環境での操作が困難であるという問題に対し、生物(タコのアームやゾウの鼻など)の軟体構造に着想を得たソフトロボティクスの可能性を議論している。
- **2013** [25th Anniversary Article: A Soft Future: From Robots and Sensor Skin to Energy Harvesters](https://www.semanticscholar.org/paper/7d2c095ea6dbab250f336e92499498ce952bf9ba) ★★★★☆ — 弾性体・軟質材料で作られたロボット、電子皮膚、エネルギーハーベスタの研究を包括的にレビューしている。
- **2014** [Electromyography data for non-invasive naturally-controlled robotic hand prostheses](https://www.semanticscholar.org/paper/0686645a028567f6221ea6bfd54ae96a8f56145c) ★★★★☆ — 手の切断患者の非侵襲的なロボット義手制御に向けて、表面筋電図・手の運動学・把持力を対応付けたベンチマークデータベースを構築した。
- **2015** [A chameleon-inspired stretchable electronic skin with interactive colour changing controlled by tactile sensing](https://www.semanticscholar.org/paper/abd1be4fd67cde8756e88c60bc0fa29d7d8ed312) ★★★★☆ — カメレオンの肌色変化に着想を得て、伸縮性と色変化と触覚をすべて溶液プロセスで統合した電子皮膚を開発した。
- **2016** [Ultraflexible organic photonic skin](https://www.semanticscholar.org/paper/ed7b0fc6ea8c56ef49070e79791d5fb032f5ecfd) ★★★★☆ — 厚さ3μmの超柔軟・三色発光ポリマーLEDと有機フォトディテクタを統合した光電型電子皮膚を開発した。
- **2017** [GelSight: High-Resolution Robot Tactile Sensors for Estimating Geometry and Force](https://www.semanticscholar.org/paper/209a2428749696b5e42a7cddde77494cf824e4fe) ★★★★★ — ソフトエラストマー表面の変形をカメラで撮像し、物体形状・接触力・スリップを高空間分解能で推定する視覚ベース触覚センサーGelSightを開発した。
- **2017** [Ultrastretchable, transparent triboelectric nanogenerator as electronic skin for biomechanical energy harvesting and tactile sensing](https://www.semanticscholar.org/paper/725da90c18240f6502452d5b4e966f1af2a88995) ★★★★☆ — エラストマーとイオンハイドロゲルをハイブリッドした超延伸性・透明な摩擦電極ナノジェネレータを開発した。
- **2018** [Skin-inspired highly stretchable and conformable matrix networks for multifunctional sensing](https://www.semanticscholar.org/paper/2219a56681200f0e8b02b6327d18a2f32cb7c1d5) ★★★★☆ — 温度・引張歪・湿度・光・磁場・圧力・近接の7種類以上の刺激を同時検出できる高延伸性マトリクスネットワーク型電子皮膚を提案した。
- **2018** [A hierarchically patterned, bioinspired e-skin able to detect the direction of applied pressure for robotics](https://www.semanticscholar.org/paper/4ddb3bc8533d87d6e24d0b6ac4f062544c6ee383) ★★★★☆ — 人間の真皮・表皮の接着構造を模した三次元構造と葉序スパイラル配置のピラミッド微細構造を持つ軟性電子皮膚を開発した。
- **2019** [Electronic Skin: Recent Progress and Future Prospects for Skin‐Attachable Devices for Health Monitoring, Robotics, and Prosthetics](https://www.semanticscholar.org/paper/55c9923a3a5bae83dd61f4e31ca5d41fc5e5248f) ★★★★☆ — 電子皮膚の最近の進展を、皮膚装着型デバイス・ロボット・義肢の3用途に絞って包括的にレビューした。
- **2019** [Trends and challenges in robot manipulation](https://www.semanticscholar.org/paper/fee1e72a23203f00943db68ba9c0e444e12097aa) ★★★★★ — ロボットマニピュレーションの進展を1960年代から現在まで包括的にレビューした。
- **2020** [DIGIT: A Novel Design for a Low-Cost Compact High-Resolution Tactile Sensor With Application to In-Hand Manipulation](https://arxiv.org/abs/2005.14679) ★★★★★ — 多指ロボットハンドでのインハンドマニピュレーションにおいて、接触力の正確な検出が課題となる中、低コストで小型かつ高解像度の触覚センサーDIGITを提案した。
- **2020** [A breathable, biodegradable, antibacterial, and self-powered electronic skin based on all-nanofiber triboelectric nanogenerators](https://www.semanticscholar.org/paper/0d7161b73995c382fc59137bb4cc119bac88592b) ★★★★☆ — 通気性・生分解性・抗菌性・自己発電を備えた電子皮膚を、全ナノファイバー摩擦電極ナノジェネレータで開発した。
- **2024** [Universal Manipulation Interface: In-The-Wild Robot Teaching Without In-The-Wild Robots](https://arxiv.org/abs/2402.10329) ★★★★★ — 人間の手元デモをそのままロボットポリシーに移せる汎用マニピュレーションインターフェースUMIを提案した。
- **2025** [AgiBot World Colosseo: A Large-Scale Manipulation Platform for Scalable and Intelligent Embodied Systems](https://arxiv.org/abs/2503.06669) ★★★★★ — 217タスク・5つの展開シナリオで100万超の軌跡を含む大規模マニピュレーションプラットフォームを構築し、既存データセットの桁違いのデータ規模を実現した。
- **2025** [Triboelectric tactile sensor for pressure and temperature sensing in high-temperature applications](https://www.semanticscholar.org/paper/b5be733e27621f6ccbba98cea96418d9a1c100f5) ★★★★☆ — 摩擦電ナノジェネレータ技術に基づき、非対称構造で圧力と温度の二重信号を独立出力する多モーダル触覚センサーを開発した。
- **2025** [HAMSTER: Hierarchical Action Models For Open-World Robot Manipulation](https://arxiv.org/abs/2502.05485) ★★★★☆ — オープンワールドのマニピュレーション向けに階層型VLAモデルHAMSTERを提案した。
- **2025** [Humanoid Locomotion and Manipulation: Current Progress and Challenges in Control, Planning, and Learning](https://arxiv.org/abs/2501.02116) ★★★★☆ — ヒューマノイドロボットの歩行とマニピュレーションについて、モデルベース手法と学習ベース手法の両面から包括的にレビューした。
- **2025** [A natural biomimetic prosthetic hand with neuromorphic tactile sensing for precise and compliant grasping](https://www.semanticscholar.org/paper/d53c065acc5f869fe97d918aa9f7888ca1d9eef6) ★★★★☆ — 軟性関節と剛性骨格を組み合わせた生体模倣の義手を提案し、人間の皮膚機構受容体に着想を得た3層のニューロモフィック触覚センサを統合した。
- **2025** [Scalable Vision-Language-Action Model Pretraining for Robotic Manipulation with Real-Life Human Activity Videos](https://arxiv.org/abs/2510.21571) ★★★★☆ — 人間手のエゴセントリック動画を自動解析し、アトミックな手活動セグメントと3D手首・カメラ運動を抽出して100万エピソードのVLA訓練データを構築した。

## センサー・ハードウェアの arXiv 新着

- **2026** [Language to Co-Design (L2D): Towards Self Evolving Robots](https://arxiv.org/abs/2612.06259) ★★★☆☆ — ロボット設計に複雑な力学と制御の専門知識が必要という課題に対し、言語プロンプトから最適化された設計とコントローラを生成する訓練不要の共設計フレームワークL2Dを提案した。
- **2026** [WAX: Grounding World-Action Representation for Cross-Embodiment Robot Learning](https://arxiv.org/abs/2612.06185) ★★★☆☆ — 異なるエンボディメント間での行動空間や運動パターンの差異により共有表現の学習が困難という課題に対し、タスク空間モーションと視覚的文脈におけるダイナミクス学習で共有アクション表現を接地させるWAXを提案した。
- **2026** [RoboMo: Bridging Humanoid Motion Generation and Whole-Body Dynamics via a Motion-Tracker-Guided Differentiable World Model](https://arxiv.org/abs/2612.06159) ★★★☆☆ — ヒューマノイドの自律全身運動制御という課題に対し、テキストや音楽から潜在空間条件付き拡散モデルで運動を生成し、微分可能ロボットワールドモデルで動力学検証するRoboMoを提案した。
- **2026** [Exploration through Splicing](https://arxiv.org/abs/2612.06076) ★★★☆☆ — 生成型ロボットポリシーやプランナーがデモに近い経路しか返さないという課題に対し、サンプリングされた複数経路を交点で切断・再接合して新しい経路を作る訓練不要の演算子スプライシングを提案した。
- **2026** [Skip the Calibration Dance: Targetless Multi-Eye Hand-Eye Calibration from Routine Robot Motion](https://arxiv.org/abs/2612.06050) ★★★★☆ — フィードフォワード再構成モデルがロボット画像からカメラ姿勢と密な幾何を得られるようになっても、計測座標系に変換するためのカメラ外部パラメータが必要であり、通常動作では独立不明スケールの短い区間しか得られずキャリブレーションに不十分という課題に対し、相対姿勢グラフで複数視点・複数スケールを統合するMEMS-HECを提案した。

(関係なさそうな論文 6 本は飛ばしました)

## この先の予定

- 来週: 測距センサ(LiDAR とレーダー)
- 再来週: ソフトロボットと低コスト・オープンなハード

---
robotics-trends / robotics-digest が 2026-12-25T23:57:42+09:00 に作成。要約はアブストラクトだけをもとにしています。
