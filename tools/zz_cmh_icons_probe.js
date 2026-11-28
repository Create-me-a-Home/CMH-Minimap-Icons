// Test-only probe, never shipped (copied into the test profile by tools/minimap_icons/capture.py).
// 1) Lists every modded living entity type: renderer family, hitbox, resource packs that already define a Xaero icon.
// 2) Then takes a Minecraft screenshot each time capture.py writes a new request to local/cmh_icons_request.json.
let cmhT0 = 0, cmhHud = false, cmhListed = false, cmhSeq = -1, cmhAt = 0, cmhPending = null, cmhPoll = 0
let cmhTry = (label, fn) => { try { return fn() } catch (e) { console.info(`CMHICONS ERR ${label} ${e}`) } }
let cmhGeo = renderer => {
  for (let c = renderer.getClass(); c != null; c = c.getSuperclass()) {
    let n = String(c.getName()).toLowerCase()
    if (n.indexOf('geckolib') >= 0 || n.indexOf('azurelib') >= 0 || n.indexOf('mod.azure') >= 0) return true
  }
  return false
}
let cmhList = () => {
  let Registries = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')
  let LivingEntity = Java.loadClass('net.minecraft.world.entity.LivingEntity')
  let WaterAnimal = Java.loadClass('net.minecraft.world.entity.animal.WaterAnimal')
  let ResourceLocation = Java.loadClass('net.minecraft.resources.ResourceLocation')
  let dispatcher = Client.getEntityRenderDispatcher()
  let n = 0
  Registries.ENTITY_TYPE.keySet().forEach(key => {
    let id = String(key)
    if (id.startsWith('minecraft:')) return
    cmhTry('type ' + id, () => {
      let type = Registries.ENTITY_TYPE.get(key)
      let e = type.create(Client.level)
      if (e == null || !(e instanceof LivingEntity)) return
      let renderer = dispatcher.getRenderer(e)
      let packs = []
      Client.getResourceManager().getResourceStack(new ResourceLocation('xaerominimap', `entity/icon/definition/${key.getNamespace()}/${key.getPath()}.json`))
        .forEach(r => packs.push(String(r.sourcePackId())))
      let dims = type.getDimensions()
      console.info('CMHICONS T ' + JSON.stringify({ id: id, renderer: String(renderer.getClass().getName()), geo: cmhGeo(renderer),
        width: dims.width, height: dims.height, category: String(type.getCategory().getName()), water: e instanceof WaterAnimal, covered_by: packs }))
      n++
      e.discard()
    })
  })
  console.info('CMHICONS LIST ' + n)
}
ClientEvents.tick(event => {
  if (!Client.player) return
  if (!cmhT0) cmhT0 = Date.now()
  if (Date.now() - cmhT0 < 40000) return
  cmhTry('screen', () => { if (Client.screen != null) Client.setScreen(null) })
  cmhTry('hud', () => { Client.options.hideGui = !cmhHud })
  if (!cmhListed) { cmhListed = true; cmhList(); console.info('CMHREADY') }
  if (cmhPending != null) {
    if (Date.now() - cmhAt < 1500) return
    let req = cmhPending
    cmhPending = null
    cmhTry('shot', () => Java.loadClass('net.minecraft.client.Screenshot').grab(Client.gameDirectory, 'cmh_icon_' + req.name + '.png',
      Client.getMainRenderTarget(), msg => console.info('CMHICONS SHOT ' + req.seq)))
    return
  }
  if (Date.now() - cmhPoll < 250) return
  cmhPoll = Date.now()
  let req = cmhTry('read', () => JsonIO.read('local/cmh_icons_request.json'))
  if (req != null) cmhHud = req.hud == true
  if (req != null && req.seq != null && Number(req.seq) != cmhSeq) {
    cmhSeq = Number(req.seq)
    cmhPending = { seq: cmhSeq, name: String(req.name) }
    cmhAt = Date.now()
  }
})
