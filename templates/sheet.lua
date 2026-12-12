--[[ sheet.lua — φίλτρο pandoc για τα έντυπα (DOCX).
Λειτουργίες: -M mode=student (προεπιλογή) | -M mode=teacher (λύσεις).
Ετικέτα σελίδων: front matter pages_label (από course.yaml → course.pages_label· "" = χωρίς σελίδες).
Σύμβαση Markdown (βλ. templates/README.md):
  ::: thymamai / paradeigma / forfast / info / teacher        πλαίσια
  ::: {.answer lines=3}  … λύση …  :::                         μαθητής: 3 γραμμές, εκπαιδευτικός: η λύση
  ::: {.lines n=2} :::                                         κενές γραμμές (και στις δύο μορφές μόνο για μαθητή)
  ::: pagebreak :::                                            αλλαγή σελίδας
  [8]{.ans w=6}                                                μαθητής: ……, εκπαιδευτικός: **8**
  [γ) 8]{.ok}                                                  σωστή επιλογή (εκπαιδευτικός: έντονο + ✔)
  ## Δραστηριότητα 1 {q=X-E1-H01-Q01 pts=2}                    κωδικός τράπεζας / μονάδες
]]
local stringify = pandoc.utils.stringify
local mode, meta_g = "student", nil

local LABELS = {
  thymamai = "Θυμάμαι", paradeigma = "Λυμένο παράδειγμα", forfast = "Για τους γρήγορους",
  figure = "", info = "Ξέρεις ότι…", teacher = "Σημείωση εκπαιδευτικού", answer = "Απάντηση",
}
local STYLE = {
  figure = "Box Figure", thymamai = "Box Thymamai", paradeigma = "Box Paradeigma", forfast = "Box Forfast",
  info = "Box Info", teacher = "Box Teacher", answer = "Box Answer",
}

local function raw(x) return pandoc.RawBlock("openxml", x) end
local function rawi(x) return pandoc.RawInline("openxml", x) end
local TAB = '<w:r><w:tab/></w:r>'

local function answer_lines(n)
  local out = {}
  for _ = 1, n do
    table.insert(out, pandoc.Div({ pandoc.Para({ rawi(TAB) }) }, { ["custom-style"] = "Answer Line" }))
  end
  return out
end

local function dots(w) return string.rep("…", tonumber(w) or 6) end

local function flatten_lists(blocks)
  local out = {}
  for _, b in ipairs(blocks) do
    if b.t == "BulletList" or b.t == "OrderedList" then
      for i, item in ipairs(b.content) do
        local mark = b.t == "BulletList" and "•  " or (tostring(i) .. ".  ")
        for j, ib in ipairs(item) do
          if (ib.t == "Plain" or ib.t == "Para") then
            local inl = ib.content:clone()
            if j == 1 then inl:insert(1, pandoc.Str(mark)) end
            table.insert(out, pandoc.Para(inl))
          else
            table.insert(out, ib)
          end
        end
      end
    else
      table.insert(out, b)
    end
  end
  return out
end

local function boxed(kind, blocks, label)
  blocks = flatten_lists(blocks)
  local content = {}
  local lab = label or LABELS[kind]
  if lab and lab ~= "" then
    table.insert(content, pandoc.Para({ pandoc.Strong({ pandoc.Str(lab) }) }))
  end
  for _, b in ipairs(blocks) do table.insert(content, b) end
  return pandoc.Div(content, { ["custom-style"] = STYLE[kind] })
end


-- Πολλαπλή επιλογή: line block με γραμμές που ξεκινούν από ☐ → 2 στήλες όταν οι επιλογές είναι σύντομες
function LineBlock(el)
  local opts = {}
  for _, line in ipairs(el.content) do
    local t = stringify(line)
    if not t:match("^☐") then return nil end
    table.insert(opts, line)
  end
  local maxlen = 0
  for _, l in ipairs(opts) do
    local n = utf8.len(stringify(l)) or 99
    if n > maxlen then maxlen = n end
  end
  local out = {}
  local per = maxlen <= 34 and 2 or 1
  local i = 1
  while i <= #opts do
    local inl = pandoc.Inlines(opts[i]):clone()
    if per == 2 and opts[i + 1] then
      inl:insert(rawi(TAB)); inl:extend(pandoc.Inlines(opts[i + 1]))
    end
    table.insert(out, pandoc.Div({ pandoc.Para(inl) }, { ["custom-style"] = "MC Line" }))
    i = i + per
  end
  return out
end

function Span(el)
  for _, k in ipairs({ "thymamai", "paradeigma", "forfast", "info", "teacher", "answer" }) do
    if el.classes:includes("key-" .. k) then
      return pandoc.Span(el.content, { ["custom-style"] = "Key " .. k })
    end
  end
  if el.classes:includes("ans") then
    if mode == "teacher" then
      return pandoc.Span(pandoc.Underline(el.content), { ["custom-style"] = "Answer Char" })
    end
    return pandoc.Str(dots(el.attributes.w))
  end
  if el.classes:includes("ok") then
    if mode == "teacher" then
      local c = el.content:clone(); c:insert(pandoc.Str(" ✔"))
      return pandoc.Span(c, { ["custom-style"] = "Answer Char" })
    end
    return el.content
  end
end

function Div(el)
  local c = el.classes
  if c:includes("pagebreak") then
    return raw('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')
  end
  if c:includes("lines") then
    if mode == "teacher" then return {} end
    return answer_lines(tonumber(el.attributes.n) or 2)
  end
  if c:includes("answer") then
    if mode == "teacher" then return boxed("answer", el.content, el.attributes.label) end
    return answer_lines(tonumber(el.attributes.lines) or 0)
  end
  if c:includes("teacher") then
    if mode ~= "teacher" and not (meta_g and meta_g.always_teacher) then return {} end
    return boxed("teacher", el.content, el.attributes.label)
  end
  for kind, _ in pairs(STYLE) do
    if c:includes(kind) then return boxed(kind, el.content, el.attributes.label) end
  end
end

function Header(el)
  local q, pts = el.attributes.q, el.attributes.pts
  if pts and pts ~= "" then
    el.content:insert(pandoc.Str("  (" .. pts .. " μ.)"))
  end
  if mode == "teacher" and q and q ~= "" then
    el.content:insert(pandoc.Space())
    el.content:insert(pandoc.Emph({ pandoc.Str("[" .. q .. "]") }))
  end
  el.attributes.q, el.attributes.pts = nil, nil
  return el
end

local function title_block(m)
  local blocks = {}
  local label = m.label and stringify(m.label) or ""
  local parts = {}
  if label ~= "" then table.insert(parts, (mode == "teacher" and m.student) and (label .. " · ΛΥΣΕΙΣ ΚΑΘΗΓΗΤΗ") or label) end
  if m.unit then table.insert(parts, "Ενότητα " .. stringify(m.unit) .. (m.unit_title and (": " .. stringify(m.unit_title)) or "")) end
  if m.hour then table.insert(parts, "Ώρα " .. stringify(m.hour)) end
  local plabel = m.pages_label and stringify(m.pages_label) or "Βιβλίο σελ."
  if m.book_pages and stringify(m.book_pages) ~= "" and plabel ~= "" then
    table.insert(parts, plabel .. " " .. stringify(m.book_pages))
  end
  if m.duration then table.insert(parts, stringify(m.duration) .. "΄") end
  local mstyle = "Meta " .. (m.type and stringify(m.type) or "sol")
  if mode == "teacher" and m.type and stringify(m.type) ~= "sm" then mstyle = "Meta sol" end
  table.insert(blocks, pandoc.Div({ pandoc.Para({ pandoc.Str(table.concat(parts, "  ·  ")) }) }, { ["custom-style"] = mstyle }))
  if m.title then table.insert(blocks, pandoc.Div({ pandoc.Para(pandoc.Inlines(m.title)) }, { ["custom-style"] = "Title" })) end
  if m.student and mode ~= "teacher" then
    table.insert(blocks, pandoc.Div({ pandoc.Para({
      pandoc.Str("Ονοματεπώνυμο:"), rawi(TAB), pandoc.Str(" Τμήμα:"), rawi(TAB), pandoc.Str(" Ημερομηνία:"), rawi(TAB) }) },
      { ["custom-style"] = "Name Line" }))
    if m.score then
      table.insert(blocks, pandoc.Div({ pandoc.Para({ pandoc.Str("Βαθμός:"), rawi(TAB),
        pandoc.Str(" / " .. stringify(m.score)) }) }, { ["custom-style"] = "Score Line" }))
    end
  end
  if m.intro then
    table.insert(blocks, pandoc.Div({ pandoc.Para(pandoc.Inlines(m.intro)) }, { ["custom-style"] = "Subtitle" }))
  end
  return blocks
end

function Pandoc(doc)
  local m = doc.meta
  meta_g = { always_teacher = m.always_teacher and true or false }
  if m.mode then mode = stringify(m.mode) end
  -- δεύτερο πέρασμα με τη σωστή λειτουργία
  doc = doc:walk({ Span = Span, Div = Div, Header = Header })
  doc = doc:walk({ LineBlock = LineBlock })
  local tb = title_block(m)
  for i = #tb, 1, -1 do table.insert(doc.blocks, 1, tb[i]) end
  doc.meta.title = nil; doc.meta.subtitle = nil; doc.meta.intro = nil
  return doc
end

return { { Pandoc = Pandoc } }
