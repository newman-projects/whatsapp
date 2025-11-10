from whatsapp_library.whatsapp_sender import WhatsAppSender

sender = WhatsAppSender()

sender.send_msg(
    name='CONTACT', # contact name in your phone
    msg="my message here", # message you want to send to them
    is_gif=False, # if you want to send image you gif 
    gif=None, # if is_gif is true put here the full location of the location of the image, gif or file 
    speed='fast' # the speed your computer can handle options are 'slow' (10s), 'medium' (5s), or 'fast' (2s)
)