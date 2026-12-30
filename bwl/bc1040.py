"""
SYNOPSIS
    Competition Types Maintenance.

    This file is part of Tartan Systems (TARTAN).

AUTHOR
    Written by Paul Malherbe, <paul@tartan.co.za>

COPYING
    Copyright (C) 2004-2026 Paul Malherbe.

    This program is free software: you can redistribute it and/or modify
    it under the terms of the GNU General Public License as published by
    the Free Software Foundation, either version 3 of the License, or
    (at your option) any later version.

    This program is distributed in the hope that it will be useful,
    but WITHOUT ANY WARRANTY; without even the implied warranty of
    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
    GNU General Public License for more details.

    You should have received a copy of the GNU General Public License
    along with this program. If not, see <https://www.gnu.org/licenses/>.
"""

import sys
sys.path.insert(0, "/home/paul/Tartan-6")
from TartanClasses import TartanDialog, Sql
from tartanFunctions import askQuestion, callModule, getNextCode

class bc1040(object):
    def __init__(self, **opts):
        self.opts = opts
        if self.setVariables():
            self.mainProcess()
            if "args" not in self.opts:
                if "wait" in self.opts:
                    self.df.mstFrame.wait_window()
                else:
                    self.opts["mf"].startLoop()

    def setVariables(self):
        self.sql = Sql(self.opts["mf"].dbm, ["bwltyp", "bwlpts", "bwlcmp"],
            prog=self.__class__.__name__)
        if self.sql.error:
            return
        return True

    def mainProcess(self):
        typ = {
            "stype": "R",
            "tables": ("bwltyp",),
            "cols": (
                ("bct_code", "", 0, "Cod"),
                ("bct_desc", "", 0, "Description", "Y"),
                ("bct_cfmat", "", 0, "F")),
            "where": [("bct_cono", "=", self.opts["conum"])]}
        r1s = (
            ("Tournament", "T"),
            ("K/Out (D)", "D"),
            ("K/Out (N)", "K"),
            ("R/Robin", "R"),
            ("Teams", "X"))
        r2s = (("Yes", "Y"), ("No", "N"))
        r3s = (("Yes", "Y"), ("Last", "N"), ("Never", "X"))
        r4s = (("None", "N"), ("Drawn", "Y"), ("Round", "R"), ("Group", "G"))
        fld = (
            (("T",0,0,0),"I@bct_code",0,"","",
                0,"Y",self.doTypCod,typ,None,("efld",)),
            (("T",0,1,0),"I@bct_desc",0,"","",
                "","N",self.doDesc,None,self.doDelete,("notblank",)),
            (("T",0,2,0),("IRB",r1s),0,"Competition Format","",
                "T","N",self.doCFmat,None,None,None,None,
                """Select the Competition Format as follows:
Tournament: The default format for tournaments.
K/Out (D): This is for all Drawn Knockout Competitions.
K/Out (N): This is for Normal Knockout Competitions.
R/Robin: This is for Round Robin Competitions.
Teams: This is for Team Competitions e.g. Club V Club."""),
            (("T",0,3,0),"I@bct_tsize",0,"","",
                4,"N",self.doTSize,None,None,("notzero",)),
            (("T",0,4,0),"I@bct_games",0,"","",
                0,"N",self.doGames,None,None,("notzero",)),
            (("T",0,5,0),"I@bct_ends",0,"","",
                21,"N",self.doEnds,None,None,("notzero",)),
            (("T",0,6,0),("IRB",r2s),0,"Groups by Position","",
                "N","N",self.doGroups,None,None,None,None,"""Yes means that teams will be split into Groups after a certain number of games based on position.
No means that teams will not be split into groups"""),
            (("T",0,7,0),"I@bct_grgame",0,"","",
                0,"N",self.doGrGame,None,None,("efld",)),
            (("T",0,8,0),"I@bct_grquant",0,"","",
                0,"N",self.doGrQuant,None,None,("efld",)),
            (("T",0,9,0),("IRB",r2s),0,"Adjust Scores","",
                "N","N",self.doAdjust,None,None,None,None,"Whether or Not "\
                "to Modify the Scores of Groups, Other than Group A, when "\
                "the Teams are Split into Groups."),
            (("T",0,10,0),"I@bct_expunge",0,"","",
                "","N",None,None,None,("efld",),None,
                "These Comma Separated Game Scores will be Cleared when "\
                "Teams are Split into Groups."),
            (("T",0,11,0),"I@bct_percent",0,"","",
                100,"N",None,None,None,("efld",),None,
                "This is the Percentage of the Remaining Game Scores which "\
                "Will be Retained when Teams are Split into Groups."),
            (("T",0,12,0),"I@bct_drawn",0,"","",
                1,"N",self.doDrawn,None,None,("efld",)),
            (("T",0,13,0),("IRB",r3s),0,"Teams Can Repeat",
                "Teams Can Play the Same Teams Again",
                "N","N",None,None,None,None,None,
                """Yes means that teams could play against each other again in ANY game.
Last means that teams could play against each other again in the FINAL game.
Never means that teams should never play against each other again."""),
            (("T",0,14,0),("IRB",r4s),0,"Different Scoring Formats","",
                "N","N",self.doDiff,None,None,None,None,
                """None means that All Games Have the Same Scoring Format.
Drawn means that Drawn and SvS Games have their own Scoring Format.
Round means Each Round has its own Scoring Format.
Group means Each Round and Each Group in the Round have their own Scoring Format."""),
            (("T",0,15,0),("IRB",r2s),0,"Final Game Play-Off","",
                "N","N",self.doPoff,None,None,None,None,
                """In the Absence of Groups select whether the Leading Teams in the Final Game will have a Play-Off."""),
            (("T",0,16,0),"I@bct_pquan",0,"","Number of Play-Off Teams",
                0,"N",None,None,None,("notzero",),None,
                """The number of teams in the Play-Off e.g. If this is 6 teams 1 and 2 will play for 1st and 2nd place, teams 3 and 4 will play for 3rd and 4th place teams 5 and 6 will play for 5th and 6th place. The rest of the teams will play Strength V Strength for 7th, 8th, 9th etc. places."""))
        but = (
            ("Print", None, self.doPrint,0,("T",0,2),None),
            ("Quit", None, self.doExit,1,None,None))
        tnd = ((self.doEnd,"y"),)
        txt = (self.doExit,)
        self.df = TartanDialog(self.opts["mf"], tops=False,
            eflds=fld, butt=but, tend=tnd, txit=txt)
        if "args" in self.opts:
            self.df.doKeyPressed("T", 0, 0, data=self.opts["args"])
            self.df.topf[0][0][1] = "OUI"
            self.df.mstFrame.wait_window()

    def doTypCod(self, frt, pag, r, c, p, i, w):
        if not w:
            self.ctype = getNextCode(self.sql, "bwltyp", "bct_code",
                where=[("bct_cono", "=", self.opts["conum"])], last=99)
            self.df.loadEntry(frt, pag, p, data=self.ctype)
        else:
            self.ctype = w
        self.old = self.sql.getRec("bwltyp", where=[("bct_cono", "=",
            self.opts["conum"]), ("bct_code", "=", self.ctype)], limit=1)
        if not self.old:
            self.newtyp = True
        else:
            self.newtyp = False
            self.cdesc = self.old[self.sql.bwltyp_col.index("bct_desc")]
            self.cfmat = self.old[self.sql.bwltyp_col.index("bct_cfmat")]
            self.tsize = self.old[self.sql.bwltyp_col.index("bct_tsize")]
            self.ends = self.old[self.sql.bwltyp_col.index("bct_ends")]
            self.groups = self.old[self.sql.bwltyp_col.index("bct_groups")]
            self.adjust = self.old[self.sql.bwltyp_col.index("bct_adjust")]
            for num, fld in enumerate(self.old[1:-1]):
                self.df.loadEntry(frt, pag, num, data=fld)
        chk = self.sql.getRec("bwlcmp", where=[("bcm_cono", "=",
            self.opts["conum"]), ("bcm_type", "=", self.ctype)], limit=1)
        if chk:
            self.exist = True
        else:
            self.exist = False

    def doDelete(self):
        if self.newtyp:
            return
        if self.exist:
            return "There are Competitions Using this Type, Not Deleted"
        self.sql.delRec("bwltyp", where=[("bct_cono", "=", self.opts["conum"]),
            ("bct_code", "=", self.ctype)])
        self.sql.delRec("bwlpts", where=[("bcp_cono", "=", self.opts["conum"]),
            ("bcp_code", "=", self.ctype)])
        self.opts["mf"].dbm.commitDbase()

    def doDesc(self, frt, pag, r, c, p, i, w):
        if self.exist:
            ok = askQuestion(self.opts["mf"].body, "Games exist",
                """There are Competitions Using this Type.

Changes Could Adversely Affect them.

Are you Sure this is what you Want to Do?""", default="no")
            if ok == "no":
                return "ff1"
            #self.sql.delRec("bwlpts", where=[("bcp_cono", "=",
            #    self.opts["conum"]), ("bcp_code", "=", self.ctype)])

    def doCFmat(self, frt, pag, r, c, p, i, w):
        self.cfmat = w

    def doTSize(self, frt, pag, r, c, p, i, w):
        if self.cfmat == "D" and w not in (2, 3):
            return "Invalid Team Size"
        self.tsize = w
        if self.cfmat in ("D", "K", "R"):
            self.df.loadEntry(frt, pag, p+1, data=0)
            return "sk1"

    def doGames(self, frt, pag, r, c, p, i, w):
        self.games = w

    def doEnds(self, frt, pag, r, c, p, i, w):
        self.ends = w
        if self.cfmat in ("D", "K", "R", "X"):
            if self.cfmat in ("D", "K", "R"):
                defs = ["N", 0, 0, "N", "", 0, 0, "N", "N", "N", 0]
            else:
                defs = ["N", 0, 0, "N", "", 0, self.games, "N", "N", "N", 0]
            for num, dat in enumerate(defs):
                self.df.loadEntry("T", 0, p+num+1, data=dat)
            self.pdiff = "N"
            return "nd"

    def doGroups(self, frt, pag, r, c, p, i, w):
        self.groups = w
        if self.groups == "N":
            self.adjust = "N"
            self.df.loadEntry(frt, pag, p+1, data=0)
            self.df.loadEntry(frt, pag, p+2, data=0)
            self.df.loadEntry(frt, pag, p+3, data=self.adjust)
            self.df.loadEntry(frt, pag, p+4, data="")
            self.df.loadEntry(frt, pag, p+5, data=0)
            return "sk5"

    def doGrGame(self, frt, pag, r, c, p, i, w):
        if not w:
            return "Invalid Game Number"
        self.grgame = w

    def doGrQuant(self, frt, pag, r, c, p, i, w):
        if not w:
            return "Invalid Game Number"
        self.grquant = w

    def doAdjust(self, frt, pag, r, c, p, i, w):
        self.adjust = w
        if self.adjust == "N":
            self.df.loadEntry(frt, pag, p+1, data="")
            self.df.loadEntry(frt, pag, p+2, data=0)
            return "sk2"

    def doDrawn(self, frt, pag, r, c, p, i, w):
        self.drawn = w

    def doDiff(self, frt, pag, r, c, p, i, w):
        if w == "G" and self.groups == "N":
            return "Groups Not Enabled"
        self.pdiff = w
        if self.groups == "Y":
            self.df.loadEntry(frt, pag, p+1, data="N")
            self.df.loadEntry(frt, pag, p+2, data=0)
            return "sk2"

    def doPoff(self, frt, pag, r, c, p, i, w):
        if w == "Y" and self.groups == "Y":
            return "Not With Groups"
        self.poff = w
        if w == "N":
            self.df.loadEntry(frt, pag, p+1, data=0)
            return "sk1"

    def doEnd(self):
        data = [self.opts["conum"]]
        data.extend(self.df.t_work[0][0])
        if self.newtyp:
            self.sql.insRec("bwltyp", data=data)
        elif data != self.old[:len(data)]:
            col = self.sql.bwltyp_col
            data.append(self.old[col.index("bct_xflag")])
            self.sql.updRec("bwltyp", data=data, where=[("bct_cono", "=",
                self.opts["conum"]), ("bct_code", "=", self.ctype)])
        self.df.setWidget(self.df.mstFrame, state="hide")
        self.perr = False
        if self.cfmat in ("D", "K"):
            chk = self.sql.getRec("bwlpts", where=[("bcp_cono", "=",
                self.opts["conum"]), ("bcp_code", "=", self.ctype)],
                limit=1)
            if not chk:
                dat = [self.opts["conum"], self.ctype, "N", 0, 0, "N", 0,
                    "N", 0, 0, 0, "N", 0, 0]
                self.sql.insRec("bwlpts", data=dat)
            self.perr = False
        elif self.pdiff == "N":
            self.doPtsFmt("N", 0)
        elif self.pdiff == "Y":
            self.doPtsFmt("D", 0)
            if not self.perr:
                self.doPtsFmt("S", 0)
                if self.poff == "Y":
                    self.doPtsFmt("Z", 0)
        elif self.pdiff == "R":
            for gme in range(1, (self.games + 1)):
                if gme <= self.drawn:
                    self.doPtsFmt("D", gme)
                else:
                    self.doPtsFmt("S", gme)
                if self.perr:
                    break
            if not self.perr and self.poff == "Y":
                self.doPtsFmt("Z", 0)
        elif self.pdiff == "G":
            for gme in range(1, (self.games + 1)):
                if gme <= self.grgame:
                    if gme <= self.drawn:
                        self.doPtsFmt("D", gme)
                    else:
                        self.doPtsFmt("S", gme)
                else:
                    for grp in range(self.grquant):
                        self.doPtsFmt("S", gme, grp+1)
                if self.perr:
                    break
        self.df.setWidget(self.df.mstFrame, state="show")
        if self.perr:
            self.opts["mf"].dbm.rollbackDbase()
            self.df.focusField("T", 0, 1)
        else:
            self.opts["mf"].dbm.commitDbase()
            if "args" in self.opts:
                self.doExit()
            else:
                self.df.focusField("T", 0, 1)

    def doPtsFmt(self, flag=None, prnd=0, pgrp=0):
        self.flag = flag
        self.prnd = prnd
        self.pgrp = pgrp
        if not prnd:
            if flag == "N":
                txt = "Scoring Format for All Games"
            elif flag == "D":
                txt = "Scoring Format for Drawn Games"
            elif flag == "S":
                txt = "Scoring Format for SvS Games"
            elif flag == "Z":
                txt = "Scoring Format for Play-Off"
        else:
            txt = "Scoring Format for Round %s" % prnd
            if pgrp:
                txt += " Group %s" % pgrp
        tit = (txt,)
        r1s = (("Yes", "Y"), ("No", "N"))
        fld = [
            [("T",0,0,0),"OUI",1,"Round","",
                prnd,"N",None,None,None,("efld",)],
            [("T",0,1,0),"OUI",1,"Group","",
                pgrp,"N",None,None,None,("efld",)],
            (("T",0,2,0),("IRB",r1s),0,"Skins","",
                "N","N",self.doSkins,None,None,None),
            (("T",0,3,0),"I@bcp_sends",0,"","",
                0,"N",self.doEndsPerSkin,None,None,("notzero",)),
            (("T",0,4,0),("IRB",r1s),0,"Points Only","",
                "N","N",self.doOnly,None,None,None,None,
                "Yes means that No Shots are to be captured and that only "\
                "Points will be used to determine positions. No means that "\
                "Shots and Points are to be captured and used to determine "\
                "positions."),
            (("T",0,5,0),"I@bcp_e_points",0,"","",
                0,"N",self.doPoints,None,None,("efld",)),
            (("T",0,6,0),"I@bcp_s_points",0,"","",
                0,"N",None,None,None,("efld",)),
            (("T",0,7,0),"I@bcp_g_points",0,"","",
                0,"N",None,None,None,("efld",)),
            (("T",0,8,0),("IRB",r1s),0,"Bonus Points","",
                "N","N",self.doBonus,None,None,None),
            (("T",0,9,0),"I@bcp_win_by",0,"","",
                0,"N",None,None,None,("efld",)),
            (("T",0,10,0),"I@bcp_lose_by",0,"","",
                0,"N",None,None,None,("efld",))]
        but = (("Quit", None, self.doPExit,1,None,None),)
        tnd = ((self.doPEnd,"y"),)
        txt = (self.doPExit,)
        self.pf = TartanDialog(self.opts["mf"], tops=True, title=tit,
            eflds=fld, butt=but, tend=tnd, txit=txt, focus=False)
        if self.flag in ("D", "S", "N", "Z"):
            self.ptype = self.flag
        acc = self.sql.getRec("bwlpts", where=[("bcp_cono",
            "=", self.opts["conum"]), ("bcp_code", "=", self.ctype),
            ("bcp_ptyp", "=", self.ptype), ("bcp_round", "=", self.prnd),
            ("bcp_group", "=", self.pgrp)], limit=1)
        if acc:
            self.newpts = False
            for num, dat in enumerate(acc[3:-1]):
                self.pf.loadEntry("T", 0, num, data=dat)
        else:
            self.newpts = True
        self.pf.focusField("T", 0, 1, clr=False)
        self.pf.mstFrame.wait_window()

    def doSkins(self, frt, pag, r, c, p, i, w):
        self.skins = w
        if self.skins == "N":
            self.pf.loadEntry(frt, pag, p+1, data=0)
            return "sk1"

    def doEndsPerSkin(self, frt, pag, r, c, p, i, w):
        if self.ends % w:
            return "Invalid Ends per Skin, Not Divisible"

    def doOnly(self, frt, pag, r, c, p, i, w):
        self.ponly = w

    def doPoints(self, frt, pag, r, c, p, i, w):
        if self.skins == "N":
            self.pf.loadEntry(frt, pag, p+1, data=0)
            return "sk1"

    def doBonus(self, frt, pag, r, c, p, i, w):
        if w == "N":
            self.pf.loadEntry(frt, pag, p+1, data=0)
            self.pf.loadEntry(frt, pag, p+2, data=0)
            return "sk2"

    def doPEnd(self):
        if not self.newpts:
            self.sql.delRec("bwlpts", where=[("bcp_cono",
                "=", self.opts["conum"]), ("bcp_code", "=", self.ctype),
                ("bcp_ptyp", "=", self.ptype), ("bcp_round", "=", self.prnd),
                ("bcp_group", "=", self.pgrp)])
        data = [self.opts["conum"], self.ctype, self.ptype]
        data.extend(self.pf.t_work[0][0])
        self.sql.insRec("bwlpts", data=data)
        self.pf.closeProcess()

    def doPExit(self):
        self.perr = True
        self.pf.closeProcess()

    def doPrint(self):
        if not self.newtyp:
            callModule(self.opts["mf"], None, "bc3080",
                coy=[self.opts["conum"], self.opts["conam"]],
                args=[self.ctype, self.cdesc])
            self.df.focusField(self.df.frt, self.df.pag, self.df.col)

    def doExit(self):
        self.df.closeProcess()
        if "args" not in self.opts:
            if "wait" not in self.opts:
                self.opts["mf"].closeLoop()

if __name__ == "__main__":
    from TartanClasses import Dbase, MainFrame
    from tartanFunctions import loadRcFile
    rcdic = loadRcFile(rcfile="/home/paul/rcf/hermanus")
    mf = MainFrame(rcdic=rcdic)
    mf.dbm = Dbase(rcdic=rcdic)
    mf.dbm.openDbase()
    opts = {"mf": mf, "conum": 1, "conam": "Test"}
    bc1040(**opts)

# vim:set ts=4 sw=4 sts=4 expandtab:
