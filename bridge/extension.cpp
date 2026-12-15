#include "fixture.hpp"
#include <godot_cpp/classes/ref_counted.hpp>
#include <godot_cpp/godot.hpp>

using namespace godot;

class WarlordsSimulation : public RefCounted {
    GDCLASS(WarlordsSimulation, RefCounted)
    World world;

protected:
    static void _bind_methods() {
        ClassDB::bind_method(D_METHOD("reset", "json"), &WarlordsSimulation::reset);
        ClassDB::bind_method(D_METHOD("step"), &WarlordsSimulation::step);
        ClassDB::bind_method(D_METHOD("tick"), &WarlordsSimulation::tick);
        ClassDB::bind_method(D_METHOD("snapshot"), &WarlordsSimulation::snapshot);
    }

public:
    String reset(const String& json) {
        try {
            world = load_scene(json.utf8().get_data());
            return {};
        } catch (const std::exception& e) {
            return String::utf8(e.what());
        }
    }

    void step() { world.step(); }
    int64_t tick() const { return world.tick(); }

    Array snapshot() const {
        Array rows;
        for (const auto& e : world.snapshot())
            rows.push_back(Array::make(e.id, String(e.type.c_str()), e.x, e.z));
        return rows;
    }
};

extern "C" GDExtensionBool GDE_EXPORT warlords_init(
        GDExtensionInterfaceGetProcAddress address, GDExtensionClassLibraryPtr library,
        GDExtensionInitialization* initialization) {
    GDExtensionBinding::InitObject init(address, library, initialization);
    init.register_initializer([](ModuleInitializationLevel level) {
        if (level == MODULE_INITIALIZATION_LEVEL_SCENE)
            GDREGISTER_CLASS(WarlordsSimulation);
    });
    init.register_terminator([](ModuleInitializationLevel) {});
    init.set_minimum_library_initialization_level(MODULE_INITIALIZATION_LEVEL_SCENE);
    return init.init();
}
