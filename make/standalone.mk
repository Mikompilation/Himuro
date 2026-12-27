# Standalone build: links the game with the SDK libraries without splat, so the code can be changed freely.
#
#   make us-extract-data    (only once, needs the original ELF)
#   make us-standalone      (or eu, jp)

VERSION ?= us

ifeq ($(VERSION),us)
BASENAME := SLUS_203.88
STACK := 0x1f00000
else ifeq ($(VERSION),eu)
BASENAME := SLES_508.21
# end of the memory
STACK := 0xffffffff
else ifeq ($(VERSION),jp)
BASENAME := SLPS_250.74
STACK := 0x1f00000
else
$(error VERSION must be us, eu or jp)
endif

.DEFAULT_GOAL := all
.DELETE_ON_ERROR:
.PHONY: all clean

BUILD := build/standalone/$(VERSION)
CONFIG := config/$(VERSION)

PYTHON := $(if $(wildcard .venv/bin/python3),.venv/bin/python3,python3)
CC := tools/cc/ee-gcc2.9-991111-01/bin/ee-gcc
CROSS := mips-ps2-decompals-
AS := $(CROSS)as
LD := $(CROSS)ld
STRIP := $(CROSS)strip

REGION := BUILD_$(shell echo $(VERSION) | tr a-z A-Z)_VERSION
DEFINES := -D$(REGION) -DMATCHING_DECOMP
INCLUDES := -Isrc -Iinclude -I$(CONFIG)/include
# without -as=/dev/null the assembler adds extra nops
CFLAGS := $(INCLUDES) $(DEFINES) -w -O2 -g2 -gstabs -Wa,-as=/dev/null

# in the same order as the original
SOURCES := \
	main/main \
	outgame/mode_slct \
	outgame/memory_album \
	main/gamemain \
	main/glob \
	os/system \
	os/fileload \
	os/key_cnf \
	os/backup \
	os/pad \
	os/eeiop/eeiop \
	os/eeiop/cdvd/eecdvd \
	os/eeiop/adpcm/ea_ctrl \
	os/eeiop/adpcm/ea_cmd \
	os/eeiop/adpcm/ea_dat \
	os/eeiop/adpcm/ea_btlmode \
	os/eeiop/adpcm/ea_gameover \
	os/eeiop/adpcm/ea_scene \
	os/eeiop/adpcm/ea_magatoki \
	os/eeiop/adpcm/ea_shinkan \
	os/eeiop/adpcm/ea_puzzle \
	os/eeiop/adpcm/ea_soul \
	os/eeiop/adpcm/ea_tape \
	os/eeiop/adpcm/ea_gdead \
	os/eeiop/adpcm/ea_event \
	os/eeiop/adpcm/ea_ghost \
	os/eeiop/adpcm/ea_autog \
	os/eeiop/adpcm/ea_hiso \
	os/eeiop/adpcm/ea_furn \
	os/eeiop/adpcm/ea_map \
	os/eeiop/eese \
	os/eeiop/se_cmd \
	os/eeiop/se_data \
	os/eeiop/se_ev \
	os/eeiop/se_trans \
	os/eeiop/se_door \
	os/eeiop/se_foot \
	os/eeiop/se_event \
	os/eeiop/se_srund \
	os/eeiop/sd_room \
	os/eeiop/se_plyr \
	common/ul_math \
	common/utility \
	graphics/graph2d/compress \
	graphics/graph2d/effect \
	graphics/graph2d/effect_sub \
	graphics/graph2d/effect_sub2 \
	graphics/graph2d/effect_scr \
	graphics/graph2d/effect_obj \
	graphics/graph2d/effect_oth \
	graphics/graph2d/effect_rdr \
	graphics/graph2d/effect_ene \
	graphics/graph2d/g2d_debug \
	graphics/graph2d/g2d_main \
	$(if $(filter eu,$(VERSION)),graphics/graph2d/subtitles) \
	graphics/graph2d/message \
	graphics/graph2d/number \
	graphics/graph2d/snapshot \
	graphics/graph2d/tim2 \
	graphics/graph2d/tim2_new \
	graphics/graph2d/rare_ene \
	graphics/graph3d/gra3d \
	graphics/graph3d/leditor \
	graphics/graph3d/load3d \
	graphics/motion/mdldat \
	graphics/motion/mdlwork \
	graphics/motion/mdlact \
	graphics/motion/mime \
	graphics/motion/accessory \
	graphics/motion/motion \
	graphics/motion/anicode \
	graphics/motion/mim_dat \
	graphics/motion/acs_dat \
	graphics/graph3d/object \
	graphics/graph3d/sce_pp3 \
	graphics/graph3d/sgsgd \
	graphics/graph3d/sglib \
	graphics/graph3d/sgsu \
	graphics/graph3d/sgdma \
	graphics/graph3d/sglight \
	graphics/graph3d/sgsup \
	graphics/graph3d/sgcam \
	graphics/graph3d/shadow \
	graphics/graph3d/mirror \
	graphics/mov/movie \
	graphics/scene/fod \
	graphics/scene/scene \
	graphics/scene/scene_dat \
	ingame/ingame \
	ingame/ig_init \
	ingame/ig_glob \
	ingame/camera/camera \
	ingame/enemy/ene_ctl \
	ingame/enemy/move_ctl \
	ingame/entry/entry \
	ingame/plyr/time_ctl \
	ingame/entry/ap_bgost \
	ingame/entry/ap_dgost \
	ingame/entry/ap_fgost \
	ingame/entry/ap_ggost \
	ingame/entry/ap_pgost \
	ingame/entry/ap_rgost \
	ingame/entry/ap_sgost \
	ingame/entry/ap_zgost \
	ingame/entry/fgst_dat \
	ingame/entry/rgst_dat \
	ingame/event/ev_main \
	ingame/event/ev_spcl \
	ingame/event/ev_load \
	ingame/event/mv_cmnd \
	ingame/info/inf_disp \
	ingame/map/map_ctrl \
	ingame/map/map_area \
	ingame/map/door_ctl \
	ingame/map/doortype \
	ingame/map/rotd_ctl \
	ingame/map/find_ctl \
	ingame/map/find_dat \
	ingame/map/furn_ctl \
	ingame/map/furn_dat \
	ingame/map/furn_eff \
	ingame/map/item_ctl \
	ingame/map/map_htck \
	ingame/map/furn_spe/furn_spe \
	ingame/map/furn_spe/fsla_main \
	ingame/map/furn_spe/fsla_dat \
	ingame/map/furn_spe/fspe_acs \
	ingame/map/furn_spe/adj_valg \
	ingame/menu/item \
	ingame/menu/gameover \
	ingame/menu/pause \
	ingame/menu/ig_album \
	ingame/menu/ig_camra \
	ingame/menu/ig_menu \
	ingame/menu/ig_spd_menu \
	ingame/menu/item_get \
	ingame/menu/ig_file \
	ingame/menu/ig_rank \
	ingame/menu/ig_glst \
	ingame/menu/ig_map \
	ingame/menu/ig_option \
	ingame/menu/sp_menu \
	ingame/map/door_conte \
	ingame/photo/photo \
	ingame/photo/pht_main \
	ingame/photo/pht_make \
	ingame/plyr/plyr_ctl \
	ingame/plyr/unit_ctl \
	edit/test_2d \
	outgame/scn_test \
	outgame/title \
	graphics/graph2d/takep_pe \
	mc/mc \
	mc/mc_main \
	mc/mc_acs \
	mc/mc_album \
	mc/mc_exec \
	mc/mc_start \
	mc/mc_icon \
	mc/mc_disp \
	mc/mc_at \
	outgame/outgame \
	outgame/btl_mode/btl_menu \
	outgame/btl_mode/btl_mode \
	outgame/btl_mode/btl_dat \
	ingame/event/wan_soul \
	ingame/event/wan_dat \
	outgame/sound_test

VU_SOURCES := \
	graphics/graph3d/vu1/sgsuv/sgsuv \
	graphics/graph3d/vu1/sgsuvp0/sgsuvp0 \
	graphics/graph3d/vu1/sgsuvp2/sgsuvp2 \
	graphics/graph3d/vu1/sgsuvs/sgsuvs

# in link order; kernl is there twice because libc needs it too
LIBRARIES := cdvd dma dev kernl pkt vu0 pad mc graph \
	mpeg pc sdr ipu m gcc c kernl

# sources with Japanese strings
EUC_JP_SOURCES := outgame/title

HEADERS := $(shell find src include $(CONFIG)/include -name '*.h')

OBJECTS := $(BUILD)/crt0.o $(SOURCES:%=$(BUILD)/src/%.o) $(VU_SOURCES:%=$(BUILD)/src/%.o)
ARCHIVES := $(sort $(LIBRARIES:%=$(BUILD)/lib/lib%.a))

all: $(BUILD)/$(BASENAME)

# the .elf also has the symbols, for debugging
$(BUILD)/$(BASENAME): $(BUILD)/$(BASENAME).elf
	@$(STRIP) $< -o $@
	@echo "built $@"

$(BUILD)/$(BASENAME).elf: $(OBJECTS) $(ARCHIVES) linker/standalone.ld
	@echo "link $@"
	@$(LD) -EL -T linker/standalone.ld --defsym _stack=$(STACK) -Map $(@:.elf=.map) -o $@ $(OBJECTS) \
		-L$(BUILD)/lib $(LIBRARIES:%=-l%)

$(BUILD)/crt0.o: src/crt0.s
	@mkdir -p $(@D)
	@echo "as $<"
	@$(AS) -EL -march=5900 -mabi=eabi -no-pad-sections -Iinclude --defsym $(REGION)=1 $< -o $@

$(BUILD)/src/%.o: src/%.c $(HEADERS)
	@mkdir -p $(@D)
	@echo "cc $<"
	@$(CC) -c $(CFLAGS) $< -o $@

$(EUC_JP_SOURCES:%=$(BUILD)/src/%.o): $(BUILD)/src/%.o: src/%.c $(HEADERS)
	@mkdir -p $(@D)
	@echo "cc $<"
	@iconv -f UTF-8 -t EUC-JP $< -o $(@:.o=.c)
	@$(CC) -c -I$(<D) $(CFLAGS) $(@:.o=.c) -o $@

$(VU_SOURCES:%=$(BUILD)/src/%.o): $(BUILD)/src/%.o: src/%.dsm $(wildcard src/graphics/graph3d/vu1/*/*.vsm) tools/python/build_vu.py
	@mkdir -p $(@D)
	@echo "vu $<"
	@$(PYTHON) tools/python/build_vu.py $< $@

$(ARCHIVES) &: $(CONFIG)/libraries.yaml $(CONFIG)/$(BASENAME) tools/python/delink.py
	@echo "delink $(CONFIG)/$(BASENAME)"
	@$(PYTHON) tools/python/delink.py $(CONFIG)/libraries.yaml $(CONFIG)/$(BASENAME) $(BUILD)/lib

clean:
	rm -rf $(BUILD)
