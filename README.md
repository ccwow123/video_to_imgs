1.输入视频重命名为video.mp4；
2.然后打开main.py,自定义分辨率CROP_W, CROP_H = 1920, 1080   # 书页宽高，一般选视频分辨率，自定义FRAME_INTERVAL = 60 # 每隔多少帧取一张，减少重复；
3.执行main.py，得到输出文件夹book_pages；
4.执行dedupe_book_pages.py，减少重复页；
5.执行yolo_page_segment.py，使用canny截取书页；
6，检查书页；
7.完成


