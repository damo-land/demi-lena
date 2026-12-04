"""Shared plumbing for the Demi Lena generation CLIs (gen_image, gen_video, spend).

Prompt blocks are NOT copied here: they are imported from tools/bakeoff.py and
tools/in_flat_test.py (see demi_gen.prompts). This package only adds the fal key loading,
spend cap/log, upload cache and the spec -> prompt glue.
"""
