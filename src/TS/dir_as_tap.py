from binascii import hexlify
import os


def NEW_HDR(type_hdr: int, fname, long: int):                      # This routine returns a new TAP header with the required parameters: header type, file name, and length of data block
    
    if (long < 0 or long > 65535):                                 # Validate data block length
        print("FATAL ERROR!!! Wrong block length")
        return
    
    if (type_hdr > 3) or (type_hdr < 0):
        print("FATAL ERROR!!! Wrong header type")                  # Also validate header type 
        return
    
    hdr = bytearray.fromhex('00')                                  # We start building the bytearray that will form the header: start with 0x00, a type header (FF=data)
    hdr += type_hdr.to_bytes(1, 'little')                          # Next, the filename passed as parameter
    hdr += f"{fname:<10}"[:10]                                     # ...trimmed to 10 bytes and left-justified with blanks
    
    long_b = int(long/256)                                         # Now we calculate LSB and MSB of block length
    long_a = int(((long/256) - long_b) * 256)
    
    hdr += long_a.to_bytes(1, 'little') + long_b.to_bytes(1, 'little')   #... and add it to the header
    hdr += bytearray.fromhex('69c18080')                           # Next, four bytes of which the second indicates array letter; the rest are ignored    
                                                                   # As we always use the same variable name ('a'), this pattern never changes
    crc = 0                                                        # Now we calculate the CRC for the entire block
    for el in hdr:
        crc = crc ^ el
        
    hdr += crc.to_bytes(1, 'little')                               #... and append it to the end of the block
    
    hdr = bytearray.fromhex('1300') + hdr                          # Now we add the (fixed) length for the header
    
    return(hdr)                                                    # and return the header
    

def NEW_TAPBLK(items, maxsize: int):                               # This routine generates a data block for storing an array, with the parameters: array items, and max size of single item
    
    num_items = len(items)

    dims = [0] * 4                                                 # This calculates LSB and MSB for both dimension of the array

    dims[1] = int((num_items)/256)  
    dims[0] = int(((num_items/256) - dims[1]) * 256)

    dims[3] = int((maxsize)/256)
    dims[2] = int(((maxsize/256) - dims[3]) * 256)

    blk = bytearray.fromhex("FF02")                                # We start a new data block: FF for data, 02 for String array type

    for el in dims:
        blk += el.to_bytes(1, 'little')                            # Now, store each LSB/MSB in blk
        print(el)
        
    for el in items:                                               # Now onto the items themselves 
        
        desc = '{message:{fill}{align}{width}}'.format(            # 'desc' will contain each item, fitted to maxsize (parameter), left-justified and filled with blanks
               message=el,
               fill=' ',
               align='<',
               width=maxsize,
                )
        blk += desc                                                # Now add 'desc' to the blk
    
    crc = 0
    for el in blk:
        crc = crc ^ el                                             # calculate CRC
    
    blk += crc.to_bytes(1, 'little')                               # and store it at the end of the blk
    
    len_blk = len(blk)
    len2 = int((len_blk)/256)                                      # Now calculate blk length's LSB/MSB 
    len1 = int(((len_blk/256) - len2) * 256)
    
    blk = len2.to_bytes(1, 'little') + blk                         #...and store it on the blk's first two positions
    blk = len1.to_bytes(1, 'little') + blk

    return(blk)                                                    # and return the blk
    

os.chdir("/TAP/")                                                  # change this to the desired workdir

dirlist = []                                                       # initialize work arrays and variables
filenames = []
filesizes = []
lengths = []
tap = []

maxlen_dir = 3
maxlen_name = 0
maxlen_size = 0

ext = ['TAP', 'TZX', 'DCK', 'ROM', 'BIN']                         # extensions to be included in file listing
starts = ['.']                                                    # first characters of files to be excluded

ordered = True

if ordered:
    listing = sorted(os.ilistdir(), key=lambda fname: fname[0].lower())
else:
    listing = [item for item in os.ilistdir()]


for item in listing:
    if item[1] == 16384:
        
        dirlist.append(item[0])                                    # we first add directories to dirlist[] array
        
        if (int(len(item[0]) > maxlen_dir)):                       # then determine dir's max name length
            maxlen_dir = len(item[0])
            
        
for item in listing:
    if item[1] == 32768:
        if (item[0][-3:].upper() not in ext) or (item[0][0] in starts):  # filter files by extension
            continue
        
        filenames.append(item[0])                                  # again, add file name to filenames[] array
        
        if (int(len(item[0]) > maxlen_name)):                      # then determine file name's max length
            maxlen_name = len(item[0])
            
        size = int(item[3])
        if size >= 1024:
            size = size / 1024
            size_txt = "%.2f" % (size) + " Kb"                     # build a string with file length info
        else:
            size_txt = str(size) + " b"
            
        filesizes.append(size_txt)                                 # and append it to the filesizes[] array
        
        if (int(len(size_txt) > maxlen_size)):                     # and determine the file size's text description max size
            maxlen_size = len(size_txt)

print(dirlist, maxlen_dir, filenames, maxlen_name, filesizes, maxlen_size)

lengths.append(str(len(dirlist)))                                 # Now, we build the first array, that contains: amount of items in dirlist[] array,
lengths.append(str(maxlen_dir))                                   # ... max length of any single item in the array, 

lengths.append(str(len(filenames)))                               # ..., amount of items in filenames[] array,  
lengths.append(str(maxlen_size))                                  # ...and max length of any single item in the filesizes[] array 

tap.append(NEW_TAPBLK(lengths, 3))                                # we now generate: a blk for the arrays size info; 
tap.append(NEW_TAPBLK(dirlist, maxlen_dir))                       # another blk with dirlist[] array of dirs in folder;
tap.append(NEW_TAPBLK(filenames, maxlen_name))                    # one more blk with filenames[] array of files in folder;
tap.append(NEW_TAPBLK(filesizes, maxlen_size))                    # and the last blk with filesizes[] array of file lengths info

print(tap)

i = 0                                                             # this index will be used to generate each block's name

with open("/TMP/dirinfo.tap", "wb") as f_out:                     # .tap file will be stored in /TMP folder
    for el in tap:
        long = len(el) - 4                                        # this is the pure data blk size stored in header; it's the block minus the first 4 bytes
        fname = "dirinfo" + str(i)
        hdr = NEW_HDR(2, fname, long)                             # generate header for each block, with parameters
        
        f_out.write(hdr)                                          # now write the header
        f_out.write(el)                                           # and then the block
    
        i += 1                                                    # increment index for block name 