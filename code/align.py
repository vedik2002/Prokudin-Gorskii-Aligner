import os
import numpy as np
import cv2

def read_image(path):
    
    img = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if img is None:
        return None
   
    if img.dtype == np.uint16:
        return img.astype(np.float32) / 65535.0
    return img.astype(np.float32) / 255.0

def split_channels(img):
    h = img.shape[0] // 3
    B = img[0:h, :]
    G = img[h:2*h, :]
    R = img[2*h:3*h, :]
    return B, G, R

def crop_border(img, percent=0.15):
   
    h, w = img.shape
    dh = int(h * percent)
    dw = int(w * percent)
    return img[dh:h-dh, dw:w-dw]

def get_features(img):
  
   
    dx = cv2.Sobel(img, cv2.CV_32F, 1, 0, ksize=3)
    dy = cv2.Sobel(img, cv2.CV_32F, 0, 1, ksize=3)
  
    return cv2.magnitude(dx, dy)

def shift(img, dx, dy):
    return np.roll(np.roll(img, dy, axis=0), dx, axis=1)

def l2_distance(a, b):
    return np.sum((a - b) ** 2)

def ncc(a, b):
    a = a - np.mean(a)
    b = b - np.mean(b)
    norm = (np.linalg.norm(a) * np.linalg.norm(b))
    return np.sum(a * b) / (norm + 1e-8)

def align_single(ref, img, window, metric):
   
    ref_feat = get_features(ref)
    img_feat = get_features(img)
    
    ref_c = crop_border(ref_feat)
    
    best_score = -np.inf if metric == "ncc" else np.inf
    best_dx, best_dy = 0, 0

    for dy in range(-window, window + 1):
        for dx in range(-window, window + 1):
        
            shifted_feat_c = crop_border(shift(img_feat, dx, dy))
            
            if metric == "ncc":
                score = ncc(ref_c, shifted_feat_c)
                if score > best_score:
                    best_score, best_dx, best_dy = score, dx, dy
            else:
                score = l2_distance(ref_c, shifted_feat_c)
                if score < best_score:
                    best_score, best_dx, best_dy = score, dx, dy

    return best_dx, best_dy

def pyramid_align(ref, img, levels=3, metric="ncc"):
    def align_recursive(ref_img, img_img, level):
      
        if level == 0 or ref_img.shape[0] < 200:
            return align_single(ref_img, img_img, window=15, metric=metric)


        ref_small = cv2.pyrDown(ref_img)
        img_small = cv2.pyrDown(img_img)


        dx_small, dy_small = align_recursive(ref_small, img_small, level-1)


        dx = dx_small * 2
        dy = dy_small * 2

        ref_feat = get_features(ref_img)
        img_feat = get_features(img_img)
        
        ref_c = crop_border(ref_feat)
        refine_window = 3 
        best_dx, best_dy = dx, dy
        best_score = -np.inf if metric == "ncc" else np.inf

        for ddy in range(-refine_window, refine_window + 1):
            for ddx in range(-refine_window, refine_window + 1):
                cur_dx, cur_dy = dx + ddx, dy + ddy
                shifted_feat_c = crop_border(shift(img_feat, cur_dx, cur_dy))
                
                if metric == "ncc":
                    score = ncc(ref_c, shifted_feat_c)
                    if score > best_score:
                        best_score, best_dx, best_dy = score, cur_dx, cur_dy
                else:
                    score = l2_distance(ref_c, shifted_feat_c)
                    if score < best_score:
                        best_score, best_dx, best_dy = score, cur_dx, cur_dy

        return best_dx, best_dy

    return align_recursive(ref, img, levels)

def reconstruct_color(path, output_dir, use_pyramid, metric):
    img_name = os.path.basename(path)
    img = read_image(path)
    if img is None: return
    
    B, G, R = split_channels(img)

    if use_pyramid:
       
        levels = 5 if path.endswith('.tif') else 3
        dxG, dyG = pyramid_align(B, G, levels=levels, metric=metric)
        dxR, dyR = pyramid_align(B, R, levels=levels, metric=metric)
    else:
        dxG, dyG = align_single(B, G, window=15, metric=metric)
        dxR, dyR = align_single(B, R, window=15, metric=metric)

    G_aligned = shift(G, dxG, dyG)
    R_aligned = shift(R, dxR, dyR)

    color = np.dstack((R_aligned, G_aligned, B))
    color = np.clip(color, 0, 1)
    
    method_str = "pyramid" if use_pyramid else "single"
    out_name = f"{os.path.splitext(img_name)[0]}_{method_str}_{metric}.jpg"
    result = (color * 255).astype(np.uint8)
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    cv2.imwrite(os.path.join(output_dir, out_name), cv2.cvtColor(result, cv2.COLOR_RGB2BGR))
    
    print(f"Processed: {img_name}")
    print(f"  G offset: ({dxG}, {dyG}) | R offset: ({dxR}, {dyR})")