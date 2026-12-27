local tally = pd.Class:new():register("tally")

function tally:initialize(sel, atoms)
   self.inlets = 1
   self.outlets = 1
   self.count = 0
   return true
end

function tally:in_1_bang()
   self.count = self.count + 1
   self:outlet(1, "float", {self.count})
end

function tally:in_1_reset()
   self.count = 0
   self:outlet(1, "float", {self.count})
end
