from PIL import Image, ImageFilter, ImageEnhance

image = Image.open('WinCopyPhoto/Elliot.png')

def test1():
    image.save('HelloWorldPrint.jpg')
    print('Размер файла:',image.size,'цветовой режим:',image.mode)

def test2():
    global image
    image = image.rotate(90)
    image.show()

def test3():
    rot_amg = image.transpose(Image.Transpose.ROTATE_90)
    rot_amg.show()

def test4(new_size):
    h_img = image.height
    w_img = image.width
    image.resize(new_size, resample=Image.Resampling.LANCZOS)
    image.save('hello.png', quality=0.01)

def test5():
    #image.convert('1').show()
    #image.filter(ImageFilter.GaussianBlur(radius=10)).show()
    image.filter(ImageFilter.SHARPEN).filter(ImageFilter.SHARPEN).filter(ImageFilter.SHARPEN).filter(ImageFilter.SHARPEN).show()

def test6():
    #ImageEnhance.Brightness(image).enhance(3).show()
    ImageEnhance.Contrast(image).enhance(10).show()






#test1()
#test3()
#test2()
test4((300,300))
#test5()
#test6()