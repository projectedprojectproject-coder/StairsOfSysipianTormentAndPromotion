window.SPRITE_DEF = {
  "version": 1,
  "accepted_formats": {
    "image": [
      "png",
      "jpg",
      "jpeg"
    ],
    "audio": [
      "mp3",
      "ogg"
    ]
  },
  "image_note": "이미지는 JPEG 또는 PNG 스프라이트 맵. 행(row)=변형, 열(column)=프레임. 프레임 (열, 행)의 픽셀 위치는 (열*frame_w, 행*frame_h)",
  "assets_dir": "assets",
  "logical_resolution": [
    320,
    180
  ],
  "pixel_scale": 4,
  "pixel_note": "에셋은 논리 해상도(320x180)의 4배 밀도(32비트 시대 느낌). 게임은 PX = pixel_scale로 나눠 그린다. tools/sprites/upgrade32.py가 16비트(2배) 원본에서 만든다",
  "sprites": {
    "player": {
      "file": "player.png",
      "frame_w": 64,
      "frame_h": 96,
      "variants": {
        "사원": 0,
        "대리": 1,
        "과장": 2,
        "간부": 3,
        "CEO": 4
      },
      "animations": {
        "idle": {
          "frames": [
            17,
            18
          ],
          "fps": 2
        },
        "step": {
          "frames": [
            2
          ],
          "fps": 8
        },
        "parry_left": {
          "frames": [
            3
          ],
          "fps": 1
        },
        "parry_right": {
          "frames": [
            4
          ],
          "fps": 1
        },
        "hit": {
          "frames": [
            5
          ],
          "fps": 1
        },
        "box_exit": {
          "frames": [
            6,
            7
          ],
          "fps": 3
        },
        "proud": {
          "frames": [
            8
          ],
          "fps": 1
        },
        "climb_r": {
          "frames": [
            19,
            20
          ],
          "fps": 14
        },
        "climb_l": {
          "frames": [
            21,
            20
          ],
          "fps": 14
        },
        "down": {
          "frames": [
            22,
            23
          ],
          "fps": 8
        },
        "parry_hit_left": {
          "frames": [
            13,
            14,
            3
          ],
          "fps": 18
        },
        "parry_hit_right": {
          "frames": [
            15,
            16,
            4
          ],
          "fps": 18
        },
        "parry_left2": {
          "frames": [
            24
          ],
          "fps": 1
        },
        "parry_hit_left2": {
          "frames": [
            25,
            26,
            24
          ],
          "fps": 18
        },
        "parry_left3": {
          "frames": [
            27
          ],
          "fps": 1
        },
        "parry_hit_left3": {
          "frames": [
            28,
            29,
            27
          ],
          "fps": 18
        },
        "parry_right2": {
          "frames": [
            30
          ],
          "fps": 1
        },
        "parry_hit_right2": {
          "frames": [
            31,
            32,
            30
          ],
          "fps": 18
        },
        "parry_right3": {
          "frames": [
            33
          ],
          "fps": 1
        },
        "parry_hit_right3": {
          "frames": [
            34,
            35,
            33
          ],
          "fps": 18
        }
      }
    },
    "rival": {
      "file": "rival.png",
      "frame_w": 64,
      "frame_h": 96,
      "variants": {
        "default": 0
      },
      "animations": {
        "walk": {
          "frames": [
            16,
            17,
            18,
            19
          ],
          "fps": 10
        },
        "attack": {
          "frames": [
            4,
            5
          ],
          "fps": 6
        },
        "leave": {
          "frames": [
            6,
            7,
            8,
            9
          ],
          "fps": 8
        },
        "climb": {
          "frames": [
            20,
            21,
            22,
            23
          ],
          "fps": 10
        },
        "down": {
          "frames": [
            24,
            25
          ],
          "fps": 8
        },
        "idle": {
          "frames": [
            26,
            27
          ],
          "fps": 2
        }
      }
    },
    "projectiles": {
      "file": "projectiles.png",
      "frame_w": 48,
      "frame_h": 48,
      "variants": {
        "default": 0
      },
      "animations": {
        "document": {
          "frames": [
            0,
            1
          ],
          "fps": 6
        },
        "clipboard": {
          "frames": [
            2,
            3
          ],
          "fps": 6
        },
        "phone": {
          "frames": [
            4,
            5
          ],
          "fps": 6
        },
        "monitor": {
          "frames": [
            6,
            7
          ],
          "fps": 5
        },
        "coffee": {
          "frames": [
            8,
            9
          ],
          "fps": 4
        },
        "suitcase": {
          "frames": [
            10,
            11
          ],
          "fps": 4
        },
        "suitcase_open": {
          "frames": [
            12
          ],
          "fps": 1
        }
      }
    },
    "warning": {
      "file": "warning.png",
      "frame_w": 32,
      "frame_h": 48,
      "variants": {
        "default": 0
      },
      "animations": {
        "blink": {
          "frames": [
            0,
            1
          ],
          "fps": 6
        }
      }
    },
    "stairs": {
      "file": "stairs.png",
      "frame_w": 176,
      "frame_h": 48,
      "variants": {
        "zone1": 0,
        "zone2": 1,
        "zone3": 2,
        "zone4": 3,
        "zone5": 4
      },
      "animations": {
        "tile": {
          "frames": [
            0
          ],
          "fps": 1
        },
        "riser": {
          "frames": [
            1
          ],
          "fps": 1
        },
        "cracked": {
          "frames": [
            2
          ],
          "fps": 1
        },
        "wet": {
          "frames": [
            3
          ],
          "fps": 1
        }
      }
    },
    "hud_icons": {
      "file": "hud_icons.png",
      "frame_w": 48,
      "frame_h": 48,
      "variants": {
        "default": 0
      },
      "animations": {
        "heart": {
          "frames": [
            0
          ],
          "fps": 1
        },
        "heart_empty": {
          "frames": [
            1
          ],
          "fps": 1
        },
        "calendar": {
          "frames": [
            2
          ],
          "fps": 1
        },
        "arrow_left": {
          "frames": [
            3
          ],
          "fps": 1
        },
        "arrow_right": {
          "frames": [
            4
          ],
          "fps": 1
        },
        "shield_q": {
          "frames": [
            5
          ],
          "fps": 1
        },
        "shield_e": {
          "frames": [
            6
          ],
          "fps": 1
        },
        "badge": {
          "frames": [
            7
          ],
          "fps": 1
        },
        "gear": {
          "frames": [
            8
          ],
          "fps": 1
        }
      }
    },
    "props": {
      "file": "props.png",
      "frame_w": 64,
      "frame_h": 96,
      "variants": {
        "default": 0
      },
      "animations": {
        "cooler": {
          "frames": [
            0
          ],
          "fps": 1
        },
        "boxes": {
          "frames": [
            1
          ],
          "fps": 1
        },
        "plant": {
          "frames": [
            2
          ],
          "fps": 1
        },
        "cabinet": {
          "frames": [
            3
          ],
          "fps": 1
        }
      }
    },
    "commuter": {
      "file": "commuter.png",
      "frame_w": 40,
      "frame_h": 80,
      "variants": {
        "default": 0
      },
      "animations": {
        "walk": {
          "frames": [
            0,
            1,
            2,
            3
          ],
          "fps": 6
        }
      }
    },
    "sticky": {
      "file": "sticky.png",
      "frame_w": 48,
      "frame_h": 48,
      "variants": {
        "pink": 0,
        "blue": 1,
        "green": 2,
        "yellow": 3,
        "white": 4
      },
      "animations": {
        "fly": {
          "frames": [
            0,
            1
          ],
          "fps": 6
        }
      }
    },
    "staff": {
      "file": "staff.png",
      "frame_w": 64,
      "frame_h": 96,
      "variants": {
        "a": 0,
        "b": 1,
        "c": 2,
        "d": 3
      },
      "animations": {
        "walk": {
          "frames": [
            0,
            1,
            2,
            3
          ],
          "fps": 6
        },
        "idle": {
          "frames": [
            4,
            5
          ],
          "fps": 2
        },
        "coffee": {
          "frames": [
            6,
            7
          ],
          "fps": 1
        },
        "type": {
          "frames": [
            8,
            9
          ],
          "fps": 6
        },
        "phone": {
          "frames": [
            10,
            11
          ],
          "fps": 2
        }
      }
    },
    "obstacles": {
      "file": "obstacles.png",
      "frame_w": 64,
      "frame_h": 64,
      "variants": {
        "chair": 0,
        "envelope": 1,
        "stapler": 2,
        "plane": 3
      },
      "animations": {
        "roll": {
          "frames": [
            0,
            1,
            2,
            3
          ],
          "fps": 12
        },
        "fly": {
          "frames": [
            0,
            1,
            2,
            3
          ],
          "fps": 10
        },
        "snap": {
          "frames": [
            0,
            1,
            2,
            3
          ],
          "fps": 10
        },
        "flap": {
          "frames": [
            0,
            1,
            2,
            3
          ],
          "fps": 14
        }
      }
    },
    "cs_hero": {
      "file": "cs_hero.png",
      "frame_w": 256,
      "frame_h": 384,
      "variants": {
        "default": 0
      },
      "animations": {
        "f0": {
          "frames": [
            0
          ],
          "fps": 1
        },
        "f1": {
          "frames": [
            1
          ],
          "fps": 1
        },
        "f2": {
          "frames": [
            2
          ],
          "fps": 1
        },
        "f3": {
          "frames": [
            3
          ],
          "fps": 1
        },
        "f4": {
          "frames": [
            4
          ],
          "fps": 1
        },
        "f5": {
          "frames": [
            5
          ],
          "fps": 1
        },
        "f6": {
          "frames": [
            6
          ],
          "fps": 1
        },
        "f7": {
          "frames": [
            7
          ],
          "fps": 1
        },
        "f8": {
          "frames": [
            8
          ],
          "fps": 1
        },
        "f9": {
          "frames": [
            9
          ],
          "fps": 1
        },
        "f10": {
          "frames": [
            10
          ],
          "fps": 1
        },
        "f11": {
          "frames": [
            11
          ],
          "fps": 1
        },
        "f12": {
          "frames": [
            12
          ],
          "fps": 1
        },
        "f13": {
          "frames": [
            13
          ],
          "fps": 1
        },
        "f14": {
          "frames": [
            14
          ],
          "fps": 1
        },
        "f15": {
          "frames": [
            15
          ],
          "fps": 1
        },
        "f16": {
          "frames": [
            16
          ],
          "fps": 1
        },
        "f17": {
          "frames": [
            17
          ],
          "fps": 1
        },
        "f18": {
          "frames": [
            18
          ],
          "fps": 1
        },
        "f19": {
          "frames": [
            19
          ],
          "fps": 1
        }
      },
      "density": 4,
      "note": "컷신 (4배 밀도: 논리 크기 = 프레임/4, 게임은 pixel_scale/density 배로 그린다)"
    },
    "cs_paper": {
      "file": "cs_paper.png",
      "frame_w": 800,
      "frame_h": 480,
      "variants": {
        "default": 0
      },
      "animations": {
        "f0": {
          "frames": [
            0
          ],
          "fps": 1
        },
        "f1": {
          "frames": [
            1
          ],
          "fps": 1
        }
      },
      "density": 4,
      "note": "컷신 (4배 밀도: 논리 크기 = 프레임/4, 게임은 pixel_scale/density 배로 그린다)"
    },
    "cs_fx": {
      "file": "cs_fx.png",
      "frame_w": 64,
      "frame_h": 64,
      "variants": {
        "default": 0
      },
      "animations": {
        "f0": {
          "frames": [
            0
          ],
          "fps": 1
        },
        "f1": {
          "frames": [
            1
          ],
          "fps": 1
        },
        "f2": {
          "frames": [
            2
          ],
          "fps": 1
        },
        "f3": {
          "frames": [
            3
          ],
          "fps": 1
        },
        "f4": {
          "frames": [
            4
          ],
          "fps": 1
        },
        "f5": {
          "frames": [
            5
          ],
          "fps": 1
        },
        "f6": {
          "frames": [
            6
          ],
          "fps": 1
        },
        "f7": {
          "frames": [
            7
          ],
          "fps": 1
        },
        "f8": {
          "frames": [
            8
          ],
          "fps": 1
        }
      },
      "density": 2,
      "note": "컷신 (2배 밀도: 논리 크기 = 프레임/2, 게임은 pixel_scale/density 배로 그린다)"
    },
    "cs_boom": {
      "file": "cs_boom.png",
      "frame_w": 192,
      "frame_h": 192,
      "variants": {
        "default": 0
      },
      "animations": {
        "f0": {
          "frames": [
            0
          ],
          "fps": 1
        },
        "f1": {
          "frames": [
            1
          ],
          "fps": 1
        },
        "f2": {
          "frames": [
            2
          ],
          "fps": 1
        },
        "f3": {
          "frames": [
            3
          ],
          "fps": 1
        },
        "f4": {
          "frames": [
            4
          ],
          "fps": 1
        },
        "f5": {
          "frames": [
            5
          ],
          "fps": 1
        },
        "f6": {
          "frames": [
            6
          ],
          "fps": 1
        },
        "f7": {
          "frames": [
            7
          ],
          "fps": 1
        },
        "boom": {
          "frames": [
            0,
            1,
            2,
            3,
            4,
            5,
            6,
            7
          ],
          "fps": 14
        }
      },
      "density": 2,
      "note": "컷신 (2배 밀도: 논리 크기 = 프레임/2, 게임은 pixel_scale/density 배로 그린다)"
    },
    "cs_button": {
      "file": "cs_button.png",
      "frame_w": 192,
      "frame_h": 160,
      "variants": {
        "default": 0
      },
      "animations": {
        "f0": {
          "frames": [
            0
          ],
          "fps": 1
        },
        "f1": {
          "frames": [
            1
          ],
          "fps": 1
        }
      },
      "density": 4,
      "note": "컷신 (4배 밀도: 논리 크기 = 프레임/4, 게임은 pixel_scale/density 배로 그린다)"
    },
    "cs_hand": {
      "file": "cs_hand.png",
      "frame_w": 480,
      "frame_h": 480,
      "variants": {
        "default": 0
      },
      "animations": {
        "f0": {
          "frames": [
            0
          ],
          "fps": 1
        },
        "f1": {
          "frames": [
            1
          ],
          "fps": 1
        },
        "f2": {
          "frames": [
            2
          ],
          "fps": 1
        },
        "f3": {
          "frames": [
            3
          ],
          "fps": 1
        },
        "f4": {
          "frames": [
            4
          ],
          "fps": 1
        }
      },
      "density": 4,
      "note": "컷신 (4배 밀도: 논리 크기 = 프레임/4, 게임은 pixel_scale/density 배로 그린다)"
    }
  },
  "images": {
    "bg_zone1": {
      "file": "bg_zone1.png",
      "w": 1280,
      "h": 720
    },
    "bg_zone2": {
      "file": "bg_zone2.png",
      "w": 1280,
      "h": 720
    },
    "bg_zone3": {
      "file": "bg_zone3.png",
      "w": 1280,
      "h": 720
    },
    "bg_zone4": {
      "file": "bg_zone4.png",
      "w": 1280,
      "h": 720
    },
    "bg_zone5": {
      "file": "bg_zone5.png",
      "w": 1280,
      "h": 720
    },
    "title_bg": {
      "file": "title_bg.png",
      "w": 1280,
      "h": 720
    },
    "logo": {
      "file": "logo.png",
      "w": 598,
      "h": 158
    },
    "bg_lobby": {
      "file": "bg_lobby.png",
      "w": 1280,
      "h": 720
    },
    "bg_result": {
      "file": "bg_result.png",
      "w": 1280,
      "h": 720
    },
    "bg_practice": {
      "file": "bg_practice.png",
      "w": 1280,
      "h": 720
    },
    "cs_office_night": {
      "file": "cs_office_night.png",
      "w": 640,
      "h": 360,
      "density": 2,
      "note": "컷신 배경 (2배 밀도: 논리 크기 = w/2 x h/2)"
    },
    "cs_office_fg": {
      "file": "cs_office_fg.png",
      "w": 640,
      "h": 360,
      "density": 2,
      "note": "컷신 배경 (2배 밀도: 논리 크기 = w/2 x h/2)"
    },
    "cs_desk_close": {
      "file": "cs_desk_close.png",
      "w": 640,
      "h": 360,
      "density": 2,
      "note": "컷신 배경 (2배 밀도: 논리 크기 = w/2 x h/2)"
    },
    "cs_desk_morning": {
      "file": "cs_desk_morning.png",
      "w": 640,
      "h": 360,
      "density": 2,
      "note": "컷신 배경 (2배 밀도: 논리 크기 = w/2 x h/2)"
    },
    "cs_rage_bg": {
      "file": "cs_rage_bg.png",
      "w": 640,
      "h": 360,
      "density": 2,
      "note": "컷신 배경 (2배 밀도: 논리 크기 = w/2 x h/2)"
    },
    "cs_window_tall": {
      "file": "cs_window_tall.png",
      "w": 640,
      "h": 720,
      "density": 2,
      "note": "컷신 배경 (2배 밀도: 논리 크기 = w/2 x h/2)"
    },
    "cs_ceo_room": {
      "file": "cs_ceo_room.png",
      "w": 640,
      "h": 360,
      "density": 2,
      "note": "컷신 배경 (2배 밀도: 논리 크기 = w/2 x h/2)"
    },
    "cs_tower_night": {
      "file": "cs_tower_night.png",
      "w": 640,
      "h": 360,
      "density": 2,
      "note": "컷신 배경 (2배 밀도: 논리 크기 = w/2 x h/2)"
    },
    "cs_office_morning": {
      "file": "cs_office_morning.png",
      "w": 640,
      "h": 360,
      "density": 2,
      "note": "컷신 배경 (2배 밀도: 논리 크기 = w/2 x h/2)"
    },
    "cs_office_morning_fg": {
      "file": "cs_office_morning_fg.png",
      "w": 640,
      "h": 360,
      "density": 2,
      "note": "컷신 배경 (2배 밀도: 논리 크기 = w/2 x h/2)"
    },
    "cs_ceo_fg": {
      "file": "cs_ceo_fg.png",
      "w": 640,
      "h": 360,
      "density": 2,
      "note": "컷신 배경 (2배 밀도: 논리 크기 = w/2 x h/2)"
    },
    "cs_button_close": {
      "file": "cs_button_close.png",
      "w": 640,
      "h": 360,
      "density": 2,
      "note": "컷신 배경 (2배 밀도: 논리 크기 = w/2 x h/2)"
    }
  },
  "sounds": {
    "bgm_loop": {
      "loop": true,
      "files": {
        "mp3": "bgm_loop.mp3",
        "ogg": "bgm_loop.ogg"
      }
    },
    "bgm_loop_tense": {
      "loop": true,
      "files": {
        "mp3": "bgm_loop_tense.mp3",
        "ogg": "bgm_loop_tense.ogg"
      }
    },
    "amb_office": {
      "loop": true,
      "files": {
        "mp3": "amb_office.mp3",
        "ogg": "amb_office.ogg"
      }
    },
    "sfx_step": {
      "loop": false,
      "files": {
        "mp3": "sfx_step.mp3",
        "ogg": "sfx_step.ogg"
      }
    },
    "sfx_parry": {
      "loop": false,
      "files": {
        "mp3": "sfx_parry.mp3",
        "ogg": "sfx_parry.ogg"
      }
    },
    "sfx_hit": {
      "loop": false,
      "files": {
        "mp3": "sfx_hit.mp3",
        "ogg": "sfx_hit.ogg"
      }
    },
    "sfx_warning": {
      "loop": false,
      "files": {
        "mp3": "sfx_warning.mp3",
        "ogg": "sfx_warning.ogg"
      }
    },
    "sfx_promote": {
      "loop": false,
      "files": {
        "mp3": "sfx_promote.mp3",
        "ogg": "sfx_promote.ogg"
      }
    },
    "sfx_gameover": {
      "loop": false,
      "files": {
        "mp3": "sfx_gameover.mp3",
        "ogg": "sfx_gameover.ogg"
      }
    },
    "sfx_click": {
      "loop": false,
      "files": {
        "mp3": "sfx_click.mp3",
        "ogg": "sfx_click.ogg"
      }
    },
    "sfx_phone_ring": {
      "loop": false,
      "files": {
        "mp3": "sfx_phone_ring.mp3",
        "ogg": "sfx_phone_ring.ogg"
      }
    },
    "sfx_cue_clipboard": {
      "loop": false,
      "files": {
        "mp3": "sfx_cue_clipboard.mp3",
        "ogg": "sfx_cue_clipboard.ogg"
      }
    },
    "sfx_cue_rival": {
      "loop": false,
      "files": {
        "mp3": "sfx_cue_rival.mp3",
        "ogg": "sfx_cue_rival.ogg"
      }
    },
    "sfx_cue_paper": {
      "loop": false,
      "files": {
        "mp3": "sfx_cue_paper.mp3",
        "ogg": "sfx_cue_paper.ogg"
      }
    },
    "sfx_monitor_shatter": {
      "loop": false,
      "files": {
        "mp3": "sfx_monitor_shatter.mp3",
        "ogg": "sfx_monitor_shatter.ogg"
      }
    },
    "sfx_light_flicker": {
      "loop": false,
      "files": {
        "mp3": "sfx_light_flicker.mp3",
        "ogg": "sfx_light_flicker.ogg"
      }
    },
    "sfx_cue_coffee": {
      "loop": false,
      "files": {
        "mp3": "sfx_cue_coffee.mp3",
        "ogg": "sfx_cue_coffee.ogg"
      }
    },
    "sfx_stair_crack": {
      "loop": false,
      "files": {
        "mp3": "sfx_stair_crack.mp3",
        "ogg": "sfx_stair_crack.ogg"
      }
    },
    "sfx_camera_flash": {
      "loop": false,
      "files": {
        "mp3": "sfx_camera_flash.mp3",
        "ogg": "sfx_camera_flash.ogg"
      }
    },
    "sfx_cue_suitcase": {
      "loop": false,
      "files": {
        "mp3": "sfx_cue_suitcase.mp3",
        "ogg": "sfx_cue_suitcase.ogg"
      }
    },
    "bgm_stage1": {
      "loop": true,
      "files": {
        "mp3": "bgm_stage1.mp3",
        "ogg": "bgm_stage1.ogg"
      }
    },
    "bgm_stage2": {
      "loop": true,
      "files": {
        "mp3": "bgm_stage2.mp3",
        "ogg": "bgm_stage2.ogg"
      }
    },
    "bgm_stage3": {
      "loop": true,
      "files": {
        "mp3": "bgm_stage3.mp3",
        "ogg": "bgm_stage3.ogg"
      }
    },
    "bgm_stage4": {
      "loop": true,
      "files": {
        "mp3": "bgm_stage4.mp3",
        "ogg": "bgm_stage4.ogg"
      }
    },
    "bgm_stage5": {
      "loop": true,
      "files": {
        "mp3": "bgm_stage5.mp3",
        "ogg": "bgm_stage5.ogg"
      }
    },
    "sfx_electric": {
      "loop": false,
      "files": {
        "mp3": "sfx_electric.mp3",
        "ogg": "sfx_electric.ogg"
      }
    },
    "sfx_cue_stapler": {
      "files": {
        "mp3": "sfx_cue_stapler.mp3",
        "ogg": "sfx_cue_stapler.ogg"
      }
    },
    "sfx_cue_sticky": {
      "files": {
        "mp3": "sfx_cue_sticky.mp3",
        "ogg": "sfx_cue_sticky.ogg"
      }
    },
    "sfx_cue_airplane": {
      "files": {
        "mp3": "sfx_cue_airplane.mp3",
        "ogg": "sfx_cue_airplane.ogg"
      }
    },
    "sfx_gaze_warn": {
      "files": {
        "mp3": "sfx_gaze_warn.mp3",
        "ogg": "sfx_gaze_warn.ogg"
      }
    },
    "sfx_gaze_laser": {
      "files": {
        "mp3": "sfx_gaze_laser.mp3",
        "ogg": "sfx_gaze_laser.ogg"
      }
    },
    "sfx_vanish": {
      "files": {
        "mp3": "sfx_vanish.mp3",
        "ogg": "sfx_vanish.ogg"
      }
    },
    "sfx_escalator": {
      "files": {
        "mp3": "sfx_escalator.mp3",
        "ogg": "sfx_escalator.ogg"
      }
    },
    "sfx_parry_perfect": {
      "files": {
        "mp3": "sfx_parry_perfect.mp3",
        "ogg": "sfx_parry_perfect.ogg"
      }
    },
    "sfx_cue_chair": {
      "files": {
        "mp3": "sfx_cue_chair.mp3",
        "ogg": "sfx_cue_chair.ogg"
      }
    },
    "sfx_chair_hop": {
      "files": {
        "mp3": "sfx_chair_hop.mp3",
        "ogg": "sfx_chair_hop.ogg"
      }
    },
    "sfx_cue_envelope": {
      "files": {
        "mp3": "sfx_cue_envelope.mp3",
        "ogg": "sfx_cue_envelope.ogg"
      }
    },
    "sfx_cs_type": {
      "loop": false,
      "files": {
        "mp3": "sfx_cs_type.mp3",
        "ogg": "sfx_cs_type.ogg"
      }
    },
    "sfx_cs_slam": {
      "loop": false,
      "files": {
        "mp3": "sfx_cs_slam.mp3",
        "ogg": "sfx_cs_slam.ogg"
      }
    },
    "sfx_cs_stamp": {
      "loop": false,
      "files": {
        "mp3": "sfx_cs_stamp.mp3",
        "ogg": "sfx_cs_stamp.ogg"
      }
    },
    "sfx_cs_rage": {
      "loop": false,
      "files": {
        "mp3": "sfx_cs_rage.mp3",
        "ogg": "sfx_cs_rage.ogg"
      }
    },
    "sfx_cs_whoosh": {
      "loop": false,
      "files": {
        "mp3": "sfx_cs_whoosh.mp3",
        "ogg": "sfx_cs_whoosh.ogg"
      }
    },
    "sfx_cs_button": {
      "loop": false,
      "files": {
        "mp3": "sfx_cs_button.mp3",
        "ogg": "sfx_cs_button.ogg"
      }
    },
    "sfx_cs_boom": {
      "loop": false,
      "files": {
        "mp3": "sfx_cs_boom.mp3",
        "ogg": "sfx_cs_boom.ogg"
      }
    },
    "sfx_cs_alarm": {
      "loop": false,
      "files": {
        "mp3": "sfx_cs_alarm.mp3",
        "ogg": "sfx_cs_alarm.ogg"
      }
    },
    "sfx_cs_title": {
      "loop": false,
      "files": {
        "mp3": "sfx_cs_title.mp3",
        "ogg": "sfx_cs_title.ogg"
      }
    }
  }
};
