#
# Expand the compact pin patterns used in _data/pins.yml.
#
#   "{X,Y,Z}_STEP_PIN"   -> X_STEP_PIN, Y_STEP_PIN, Z_STEP_PIN
#   "FAN{0..3}_PIN"      -> FAN0_PIN ... FAN3_PIN      "E0..E7" and "0..3" are ranges
#   "FIL_RUNOUT{,2..4}_PIN" -> FIL_RUNOUT_PIN, FIL_RUNOUT2_PIN ...  (an empty alternative is allowed)
#
# pin_names   - filter: pattern -> array of names
# pin_label   - filter: pattern -> display text, with the full axis list shown as ‹axis›
#
module Jekyll
  module MarlinPinNames
    AXES = 'X,Y,Z,I,J,K,U,V,W,X2,Y2,Z2,Z3,Z4,E0..E7'
    RANGE = /\A([A-Za-z_]*)(\d+)\.\.([A-Za-z_]*)(\d+)\z/

    def self.expand(s)
      m = s.match(/\{([^{}]*)\}/) or return [s]
      m.captures[0].split(',', -1).flat_map do |alt|
        alts = (r = alt.match(RANGE)) ? (r[2].to_i..r[4].to_i).map { |i| "#{r[1]}#{i}" } : [alt]
        alts.flat_map { |a| expand(m.pre_match + a + m.post_match) }
      end
    end

    def pin_names(pattern)
      MarlinPinNames.expand(pattern.to_s)
    end

    def pin_label(pattern)
      pattern.to_s.gsub("{#{AXES}}", '‹axis›')
    end
  end
end

Liquid::Template.register_filter(Jekyll::MarlinPinNames)
