use wasm_bindgen::prelude::*;
use std::f32::consts::PI;

#[wasm_bindgen]
pub fn generate_ply(time: f32, count: usize) -> Vec<u8> {
    let mut buffer = Vec::new();
    
    // Header
    let mut header_content = format!(
        "ply\n\
        format binary_little_endian 1.0\n\
        element vertex {}\n\
        property float x\n\
        property float y\n\
        property float z\n\
        property float scale_0\n\
        property float scale_1\n\
        property float scale_2\n\
        property float rot_0\n\
        property float rot_1\n\
        property float rot_2\n\
        property float rot_3\n\
        property float f_dc_0\n\
        property float f_dc_1\n\
        property float f_dc_2\n\
        property float opacity\n",
        count
    );

    // Padding for 4-byte alignment
    let end_marker = "end_header\n";
    let current_len = header_content.len() + end_marker.len();
    let remainder = current_len % 4;
    
    if remainder != 0 {
        let pad_len = 4 - remainder;
        for _ in 0..pad_len {
            header_content.push(' ');
        }
    }
    
    header_content.push_str(end_marker);
    buffer.extend_from_slice(header_content.as_bytes());

    // 7 Rainbow Records
    // We split the count into 7 chunks
    let num_records = 7;
    let points_per_record = count / num_records;
    
    // Record Parameters
    let inner_radius = 2.0_f32;
    let outer_radius = 8.0_f32; // Smaller records
    
    // Positions for 7 records (Randomly floating in space)
    // Deterministic random positions
    let record_positions: [(f32, f32, f32); 7] = [
        (0.0, 0.0, 0.0),      // Center
        (15.0, 5.0, 10.0),    // Right Up
        (-15.0, -5.0, 10.0),  // Left Down
        (5.0, 15.0, -10.0),   // Up Back
        (-5.0, -15.0, -10.0), // Down Back
        (10.0, -10.0, 5.0),   // Right Down Front
        (-10.0, 10.0, -5.0),  // Left Up Back
    ];
    
    // Rotations (Euler angles)
    let record_rotations: [(f32, f32, f32); 7] = [
        (0.0, 0.0, 0.0),
        (0.5, 0.5, 0.0),
        (-0.5, 0.5, 0.0),
        (0.5, -0.5, 0.0),
        (-0.5, -0.5, 0.0),
        (1.0, 0.0, 0.5),
        (0.0, 1.0, 0.5),
    ];

    for i in 0..count {
        let record_idx = (i / points_per_record).min(num_records - 1);
        let point_idx = i % points_per_record;
        
        let (cx, cy, cz) = record_positions[record_idx];
        let (rx_angle, ry_angle, rz_angle) = record_rotations[record_idx];
        
        // Record Disc Generation
        let t = point_idx as f32 / points_per_record as f32;
        
        // Spiral filling
        let r = inner_radius + t * (outer_radius - inner_radius);
        
        // Angle: rotate many times
        let rotations = 50.0_f32;
        let theta = t * rotations * 2.0 * PI + time * 0.5 + (record_idx as f32); // Offset rotation
        
        // Local Position
        let lx = r * theta.cos();
        let ly = r * theta.sin();
        let lz = 0.0;
        
        // Apply Rotation to Local Position
        // Simplified rotation logic (Euler)
        // Rotate X
        let y1 = ly * rx_angle.cos() - lz * rx_angle.sin();
        let z1 = ly * rx_angle.sin() + lz * rx_angle.cos();
        let x1 = lx;
        
        // Rotate Y
        let x2 = x1 * ry_angle.cos() + z1 * ry_angle.sin();
        let z2 = -x1 * ry_angle.sin() + z1 * ry_angle.cos();
        let y2 = y1;
        
        // Rotate Z
        let x3 = x2 * rz_angle.cos() - y2 * rz_angle.sin();
        let y3 = x2 * rz_angle.sin() + y2 * rz_angle.cos();
        let z3 = z2;
        
        // World Position
        let x = cx + x3;
        let y = cy + y3;
        let z = cz + z3;
        
        // Position
        buffer.extend_from_slice(&x.to_le_bytes());
        buffer.extend_from_slice(&y.to_le_bytes());
        buffer.extend_from_slice(&z.to_le_bytes());
        
        // Scale: Flattened along Z (local), small points
        // We need to rotate the scale/rotation matrix too, but for points it's fine.
        // Actually, if we flatten Z, and rotate the points, the "flatness" should align with rotation.
        // But for simplicity, we just make them small spheres for now, or just flat.
        // To properly rotate splats, we need quaternion.
        // Let's just make them small spheres for now to avoid rotation math for quaternions per point.
        // Or just keep them identity and flat in Z (world), which might look weird if record is tilted.
        // Let's make them small uniform spheres.
        let scale_val = 0.05_f32;
        let sx = scale_val.ln();
        let sy = scale_val.ln();
        let sz = scale_val.ln(); // Uniform scale
        
        buffer.extend_from_slice(&sx.to_le_bytes());
        buffer.extend_from_slice(&sy.to_le_bytes());
        buffer.extend_from_slice(&sz.to_le_bytes());
        
        // Rotation (Identity)
        buffer.extend_from_slice(&1.0_f32.to_le_bytes());
        buffer.extend_from_slice(&0.0_f32.to_le_bytes());
        buffer.extend_from_slice(&0.0_f32.to_le_bytes());
        buffer.extend_from_slice(&0.0_f32.to_le_bytes());
        
        // Color: Rainbow along radius
        // Hue depends on r
        let norm_r = (r - inner_radius) / (outer_radius - inner_radius);
        let hue = norm_r; // 0 to 1 spectrum
        let (r_col, g_col, b_col) = hsv_to_rgb(hue, 1.0, 1.0);
        
        let sh_r = (r_col - 0.5) / 0.2820948;
        let sh_g = (g_col - 0.5) / 0.2820948;
        let sh_b = (b_col - 0.5) / 0.2820948;
        
        buffer.extend_from_slice(&sh_r.to_le_bytes());
        buffer.extend_from_slice(&sh_g.to_le_bytes());
        buffer.extend_from_slice(&sh_b.to_le_bytes());
        
        // Opacity
        let opacity_val = 0.9_f32;
        let opacity_logit = (opacity_val / (1.0 - opacity_val)).ln();
        buffer.extend_from_slice(&opacity_logit.to_le_bytes());
    }
    
    buffer
}

#[wasm_bindgen]
pub fn generate_jet_ply(speed_ratio: f32, count: usize) -> Vec<u8> {
    let mut buffer = Vec::new();
    
    // Header
    let mut header_content = format!(
        "ply\n\
        format binary_little_endian 1.0\n\
        element vertex {}\n\
        property float x\n\
        property float y\n\
        property float z\n\
        property float scale_0\n\
        property float scale_1\n\
        property float scale_2\n\
        property float rot_0\n\
        property float rot_1\n\
        property float rot_2\n\
        property float rot_3\n\
        property float f_dc_0\n\
        property float f_dc_1\n\
        property float f_dc_2\n\
        property float opacity\n",
        count
    );

    // Padding for 4-byte alignment
    let end_marker = "end_header\n";
    let current_len = header_content.len() + end_marker.len();
    let remainder = current_len % 4;
    
    if remainder != 0 {
        let pad_len = 4 - remainder;
        for _ in 0..pad_len {
            header_content.push(' ');
        }
    }
    
    header_content.push_str(end_marker);
    buffer.extend_from_slice(header_content.as_bytes());

    let tunnel_length = 100.0_f32;
    let radius = 10.0_f32;
    
    // Generate Tube Lines
    for i in 0..count {
        let _t = i as f32 / count as f32;
        
        // Random distribution on cylinder surface
        // Use deterministic random based on index to keep positions stable frame-to-frame if count doesn't change
        let seed = i as f32;
        let r1 = (seed * 12.9898).sin().abs(); // 0-1
        let r2 = (seed * 78.233).sin().abs(); // 0-1
        
        // Angle around tube
        let angle = r1 * 2.0 * PI;
        
        // Position along Z
        let z = r2 * tunnel_length;
        
        let x = radius * angle.cos();
        let y = radius * angle.sin();
        
        // Position
        buffer.extend_from_slice(&x.to_le_bytes());
        buffer.extend_from_slice(&y.to_le_bytes());
        buffer.extend_from_slice(&z.to_le_bytes());
        
        // Scale:
        // Width (X/Y local) depends on speed?
        // Length (Z local) depends on speed.
        // Base scale
        let base_thickness = 0.05_f32;
        let base_length = 0.5_f32;
        
        // At high speed, length increases significantly (streaking)
        // speed_ratio: 0.0 (4km/h) to 1.0 (Light Speed)
        // Let's make it dramatic.
        let stretch = 1.0 + speed_ratio * 50.0; // Up to 50x length
        let length = base_length * stretch;
        
        // Width might get thinner to look sharper?
        let thickness = base_thickness / (1.0 + speed_ratio * 2.0);
        
        let sx = thickness.ln();
        let sy = thickness.ln();
        let sz = length.ln();
        
        buffer.extend_from_slice(&sx.to_le_bytes());
        buffer.extend_from_slice(&sy.to_le_bytes());
        buffer.extend_from_slice(&sz.to_le_bytes());
        
        // Rotation:
        // We need the splats to align with Z axis.
        // Default Identity is aligned?
        // Identity quaternion (1,0,0,0) usually means no rotation.
        // If the splat is defined as a sphere/ellipsoid axis aligned, then scaling Z makes it long in Z.
        // Yes.
        
        buffer.extend_from_slice(&1.0_f32.to_le_bytes());
        buffer.extend_from_slice(&0.0_f32.to_le_bytes());
        buffer.extend_from_slice(&0.0_f32.to_le_bytes());
        buffer.extend_from_slice(&0.0_f32.to_le_bytes());
        
        // Color: White only
        // SH for White (RGB 1,1,1)
        // SH_0 = (Color - 0.5) / 0.282...
        // 1.0 - 0.5 = 0.5
        // 0.5 / 0.2820948 = 1.77245
        let sh_val = 1.77245_f32;
        
        buffer.extend_from_slice(&sh_val.to_le_bytes());
        buffer.extend_from_slice(&sh_val.to_le_bytes());
        buffer.extend_from_slice(&sh_val.to_le_bytes());
        
        // Opacity
        let opacity_val = 0.8_f32;
        let opacity_logit = (opacity_val / (1.0 - opacity_val)).ln();
        buffer.extend_from_slice(&opacity_logit.to_le_bytes());
    }
    
    buffer
}

#[wasm_bindgen]
pub fn generate_harusame_ply(time: f32, count: usize) -> Vec<u8> {
    let mut buffer = Vec::new();
    
    // Header
    let mut header_content = format!(
        "ply\n\
        format binary_little_endian 1.0\n\
        element vertex {}\n\
        property float x\n\
        property float y\n\
        property float z\n\
        property float scale_0\n\
        property float scale_1\n\
        property float scale_2\n\
        property float rot_0\n\
        property float rot_1\n\
        property float rot_2\n\
        property float rot_3\n\
        property float f_dc_0\n\
        property float f_dc_1\n\
        property float f_dc_2\n\
        property float opacity\n",
        count
    );

    // Padding for 4-byte alignment
    let end_marker = "end_header\n";
    let current_len = header_content.len() + end_marker.len();
    let remainder = current_len % 4;
    
    if remainder != 0 {
        let pad_len = 4 - remainder;
        for _ in 0..pad_len {
            header_content.push(' ');
        }
    }
    
    header_content.push_str(end_marker);
    buffer.extend_from_slice(header_content.as_bytes());

    let range_width = 20.0_f32;
    let range_height = 20.0_f32;
    let range_depth = 20.0_f32;

    for i in 0..count {
        // Random-like deterministic position based on index
        let seed = i as f32;
        let r1 = (seed * 12.9898).sin() * 43758.5453;
        let r2 = (seed * 78.233).sin() * 43758.5453;
        let r3 = (seed * 37.719).sin() * 43758.5453;
        
        let rx = (r1.fract() - 0.5) * range_width;
        let rz = (r2.fract() - 0.5) * range_depth;
        
        // Falling motion
        let speed = 2.0 + r3.fract() * 2.0; // Random speed
        let initial_y = (r3.fract() - 0.5) * range_height;
        
        // y goes from top to bottom
        let y_raw = initial_y - time * speed;
        // Wrap around range_height/2 to -range_height/2
        // We want strict wrapping to keep them inside the box
        let y_norm = (y_raw / range_height).fract(); // 0 to -1 approx
        let y = ((y_norm + 1.0).fract() - 0.5) * range_height;
        
        // Normalized height (0.0 at bottom, 1.0 at top)
        let h_norm = (y + range_height / 2.0) / range_height;
        
        // Swaying motion (Fantastical breeze)
        let sway_x = (time * 1.5 + y * 0.2).sin() * 0.5;
        let sway_z = (time * 1.2 + y * 0.3).cos() * 0.5;
        
        let x = rx + sway_x;
        let z = rz + sway_z;
        
        // Position
        buffer.extend_from_slice(&x.to_le_bytes());
        buffer.extend_from_slice(&y.to_le_bytes());
        buffer.extend_from_slice(&z.to_le_bytes());
        
        // Scale: Long and thin (Harusame)
        let len = 0.8_f32; // Longer lines
        let thickness = 0.02_f32;
        
        let sx = thickness.ln();
        let sy = len.ln(); // Long in Y
        let sz = thickness.ln();
        
        buffer.extend_from_slice(&sx.to_le_bytes());
        buffer.extend_from_slice(&sy.to_le_bytes());
        buffer.extend_from_slice(&sz.to_le_bytes());
        
        // Rotation
        let r0 = 1.0_f32;
        let r1 = 0.0_f32;
        let r2 = 0.0_f32;
        let r3 = 0.0_f32;
        buffer.extend_from_slice(&r0.to_le_bytes());
        buffer.extend_from_slice(&r1.to_le_bytes());
        buffer.extend_from_slice(&r2.to_le_bytes());
        buffer.extend_from_slice(&r3.to_le_bytes());
        
        // Color: Rainbow changing with height and time
        let hue = (x / range_width + y / range_height * 0.5 + time * 0.1).fract();
        let (r_col, g_col, b_col) = hsv_to_rgb(hue, 0.6, 1.0); // More vibrant
        
        let sh_r = (r_col - 0.5) / 0.2820948;
        let sh_g = (g_col - 0.5) / 0.2820948;
        let sh_b = (b_col - 0.5) / 0.2820948;
        
        buffer.extend_from_slice(&sh_r.to_le_bytes());
        buffer.extend_from_slice(&sh_g.to_le_bytes());
        buffer.extend_from_slice(&sh_b.to_le_bytes());
        
        // Opacity: Fade out at bottom
        // Base opacity 0.6, fades to 0
        let fade = h_norm.powf(0.5); // Non-linear fade for smoother look
        let opacity_val = 0.6_f32 * fade;
        // Avoid 0 or 1 exactly for logit
        let opacity_clamped = opacity_val.max(0.01).min(0.99);
        let opacity_logit = (opacity_clamped / (1.0 - opacity_clamped)).ln();
        buffer.extend_from_slice(&opacity_logit.to_le_bytes());
    }
    
    buffer
}

fn hsv_to_rgb(h: f32, s: f32, v: f32) -> (f32, f32, f32) {
    let h = (h % 1.0 + 1.0) % 1.0; // wrap to 0-1
    let i = (h * 6.0).floor() as i32;
    let f = h * 6.0 - i as f32;
    let p = v * (1.0 - s);
    let q = v * (1.0 - f * s);
    let t = v * (1.0 - (1.0 - f) * s);
    
    match i % 6 {
        0 => (v, t, p),
        1 => (q, v, p),
        2 => (p, v, t),
        3 => (p, q, v),
        4 => (t, p, v),
        _ => (v, p, q),
    }
}
