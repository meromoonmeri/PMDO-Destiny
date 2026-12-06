// Banc partiel : générateurs RogueElements réels, mais contexte d'exemple.
// N'exécute PAS les étapes PMDO/Lua, coffres, rencontres, ni eau ou feuillage.
using System;
using System.IO;
using System.Linq;
using System.Text.Json;
using RogueElements;
using RogueElements.Examples;
using RogueElements.Examples.Ex4_Stairs;

class VaultComponent : RoomComponent { public override RoomComponent Clone() => new VaultComponent(); }
class Program
{
    static JsonElement Step(JsonElement floor, string name) => floor.GetProperty("GenSteps")
        .EnumerateArray().Select(s => s.GetProperty("Value"))
        .Single(s => s.GetProperty("$type").GetString().Contains("." + name + "`"));

    static RandRange Range(JsonElement x) => new RandRange(x.GetProperty("Min").GetInt32(), x.GetProperty("Max").GetInt32());

    static RoomGenAngledHall<MapGenContext> Hall(JsonElement x) => new RoomGenAngledHall<MapGenContext>(
        x.GetProperty("HallTurnBias").GetInt32(), Range(x.GetProperty("Width")), Range(x.GetProperty("Height")));

    static void Main(string[] args)
    {
        string json = args.Length > 0 ? args[0] : "game/Data/Zone/lost_wood.json";
        int count = args.Length > 1 ? int.Parse(args[1]) : 200;
        using StreamWriter ascii = args.Length > 2 ? new StreamWriter(args[2]) : null;
        ascii?.WriteLine("Exemples partiels RogueElements : murs #, sol ., départ <, escalier >. Sans eau ni décor ni événements PMDO.\n");
        using var doc = JsonDocument.Parse(File.ReadAllText(json));
        JsonElement segments = doc.RootElement.GetProperty("Object").GetProperty("Segments");
        GenContextDebug.OnError += ex => throw new Exception("Erreur interceptée pendant la génération", ex);
        int total = 0;
        for (int s = 0; s < segments.GetArrayLength(); s++)
        {
            JsonElement floors = segments[s].GetProperty("Floors");
            for (int f = 0; f < floors.GetArrayLength(); f++)
            {
                JsonElement floor = floors[f], grid = Step(floor, "InitGridPlanStep"),
                    connect = Step(floor, "ConnectGridBranchStep"), stairs = Step(floor, "FloorStairsStep");
                JsonElement path = floor.GetProperty("GenSteps").EnumerateArray().Select(x => x.GetProperty("Value")).Single(x => {
                    string t = x.GetProperty("$type").GetString();
                    return t.Contains(".GridPathBranch`") || t.Contains(".GridPathCircle`") || t.Contains(".GridPathGrid`");
                });
                for (ulong seed = 1; seed <= (ulong)count; seed++)
                {
                    var c = new MapGenContext(); c.InitSeed(seed);
                    new InitGridPlanStep<MapGenContext>(grid.GetProperty("CellWall").GetInt32()) {
                        CellX = grid.GetProperty("CellX").GetInt32(), CellY = grid.GetProperty("CellY").GetInt32(),
                        CellWidth = grid.GetProperty("CellWidth").GetInt32(), CellHeight = grid.GetProperty("CellHeight").GetInt32()
                    }.Apply(c);
                    var rooms = new SpawnList<RoomGen<MapGenContext>>();
                    foreach (var item in path.GetProperty("GenericRooms").GetProperty("$values").EnumerateArray()) {
                        var spawn = item.GetProperty("Spawn"); string type = spawn.GetProperty("$type").GetString();
                        RandRange w = Range(spawn.GetProperty("Width")), h = Range(spawn.GetProperty("Height"));
                        RoomGen<MapGenContext> room = type.Contains("RoomGenBump") ? new RoomGenBump<MapGenContext>(w, h, Range(spawn.GetProperty("BumpPercent"))) :
                            type.Contains("RoomGenCave") ? new RoomGenCave<MapGenContext>(w, h) :
                            type.Contains("RoomGenRound") ? new RoomGenRound<MapGenContext>(w, h) : throw new Exception("Type de salle non pris en charge : " + type);
                        rooms.Add(room, item.GetProperty("Rate").GetInt32());
                    }
                    var halls = new SpawnList<PermissiveRoomGen<MapGenContext>>();
                    foreach (var item in path.GetProperty("GenericHalls").GetProperty("$values").EnumerateArray())
                        halls.Add(Hall(item.GetProperty("Spawn")), item.GetProperty("Rate").GetInt32());
                    string pathType = path.GetProperty("$type").GetString();
                    GridPathStartStepGeneric<MapGenContext> generator;
                    if (pathType.Contains(".GridPathBranch`"))
                        generator = new GridPathBranch<MapGenContext> { RoomRatio = Range(path.GetProperty("RoomRatio")), BranchRatio = Range(path.GetProperty("BranchRatio")), NoForcedBranches = path.GetProperty("NoForcedBranches").GetBoolean() };
                    else if (pathType.Contains(".GridPathCircle`"))
                        generator = new GridPathCircle<MapGenContext> { CircleRoomRatio = Range(path.GetProperty("CircleRoomRatio")), Paths = Range(path.GetProperty("Paths")) };
                    else
                        generator = new GridPathGrid<MapGenContext> { RoomRatio = path.GetProperty("RoomRatio").GetInt32(), HallRatio = path.GetProperty("HallRatio").GetInt32() };
                    generator.GenericRooms = rooms; generator.GenericHalls = halls; generator.Apply(c);
                    new ConnectGridBranchStep<MapGenContext>(connect.GetProperty("ConnectPercent").GetInt32()) {
                        GenericHalls = new PresetPicker<PermissiveRoomGen<MapGenContext>>(Hall(connect.GetProperty("GenericHalls").GetProperty("ToSpawn")))
                    }.Apply(c);
                    new DrawGridToFloorStep<MapGenContext>().Apply(c);
                    // Reproduit la géométrie de l'ajout de la salle spéciale.
                    // Son scellement, ses ennemis et tous les composants PMDC ne sont pas exécutés.
                    bool vault = floor.GetProperty("GenSteps").EnumerateArray().Any(x => x.GetProperty("Value").GetProperty("$type").GetString().Contains(".AddConnectedRoomsStep`"));
                    if (vault) {
                        new ResizeFloorStep<MapGenContext>(new Loc(16,16), Dir8.None, Dir8.DownRight).Apply(c);
                        new ClampFloorStep<MapGenContext>(Loc.Zero, new Loc(78,54)).Apply(c);
                        int before = c.RoomPlan.RoomCount;
                        var extra = new AddConnectedRoomsStep<MapGenContext> {
                            Amount = new RandRange(1,1), HallPercent = 100,
                            GenericRooms = new PresetPicker<RoomGen<MapGenContext>>(new RoomGenCross<MapGenContext>(new RandRange(4,4),new RandRange(4,4),new RandRange(3,3),new RandRange(3,3))),
                            GenericHalls = new PresetPicker<PermissiveRoomGen<MapGenContext>>(new RoomGenAngledHall<MapGenContext>(0,new RandRange(2,4),new RandRange(2,4)))
                        };
                        extra.RoomComponents.Set(new VaultComponent()); extra.HallComponents.Set(new VaultComponent());
                        extra.Apply(c);
                        if (c.RoomPlan.RoomCount != before + 1) throw new Exception($"Salle spéciale non placée : segment={s} étage={f} graine={seed}");
                        new ClampFloorStep<MapGenContext>(Loc.Zero, Loc.Zero).Apply(c);
                    }
                    new DrawFloorToTileStep<MapGenContext>(1).Apply(c);
                    var placeStairs = new FloorStairsStep<MapGenContext, StairsUp, StairsDown>(stairs.GetProperty("MinDistance").GetInt32(), new StairsUp(), new StairsDown());
                    if (vault) placeStairs.Filters.Add(new RoomFilterComponent(true, new VaultComponent()));
                    placeStairs.Apply(c);
                    if (c.GenEntrances.Count != 1 || c.GenExits.Count != 1 || c.GenEntrances[0].Loc == c.GenExits[0].Loc || c.GenEntrances[0].Loc == Loc.Zero || c.GenExits[0].Loc == Loc.Zero)
                        throw new Exception($"Escalier absent ou invalide seg={s}, étage={f}, seed={seed}");
                    new DetectIsolatedStairsStep<MapGenContext, StairsUp, StairsDown>().Apply(c);
                    if (seed == 1 && ascii != null) {
                        ascii.WriteLine($"\nSegment {s}, étage {f+1} — graine {seed}\n");
                        for (int y = 0; y < c.Height; y++) {
                            for (int x = 0; x < c.Width; x++) {
                                var loc = new Loc(x, y);
                                char ch = c.Map.Tiles[x][y].ID == BaseMap.WALL_TERRAIN_ID ? '#' : '.';
                                if (c.GenEntrances[0].Loc == loc) ch = '<';
                                if (c.GenExits[0].Loc == loc) ch = '>';
                                ascii.Write(ch);
                            }
                            ascii.WriteLine();
                        }
                    }
                    total++;
                }
                Console.WriteLine($"Segment {s}, étage {f+1} : {count} graines OK (géométrie simplifiée).");
            }
        }
        Console.WriteLine($"Total : {total}. Limite : hors étapes PMDO/Lua, eau, coffre et rencontres.");
    }
}
